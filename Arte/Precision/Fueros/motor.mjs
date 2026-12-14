// Dos lecturas aisladas del mismo motor y dos estados locales de la geometría.
// Ejecutar en Node 24. El ensayo nunca escribe en los módulos web.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import muros from './mobiliario_fueros.json' with {type:'json'}
import V from './Perfil.json' with {type:'json'}
import pie from './PieFueros.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const raiz='../../../PrototipoWeb/',corpus=raiz+'contornos.json',todos=JSON.parse(leer(corpus))
const sin=todos.filter(p=>p.id!=='Fueros'),con=[...sin,...muros]
const fuentes=['mobiliario_fueros.json','Perfil.json','Fueros_ensayo.glb','motor.mjs','PieFueros.json','../../Nube/suelo2025.json',...['geo.js','borde.js','transeuntes.js','turno.js','motor.js','mision.js','control.json','contornos.json','llegada.js'].map(n=>raiz+n)]
const huellas=Object.fromEntries(fuentes.map(n=>[n,sha(n)])),red=n=>+n.toFixed(6)
export async function cargar(actual){
 let aplicado=0,bordes=0
 const sufijo=actual?'?ensayo_fueros':'?referencia_fueros'
 const reg=registerHooks({
  resolve(nombre,ctx,sig){
   const r=sig(nombre,ctx)
   if(!ctx.parentURL?.endsWith(sufijo))return r
   if(r.url===url(corpus).href){aplicado++;return {...r,url:'data:application/json,'+encodeURIComponent(JSON.stringify(actual?con:sin)),format:'json'}}
   return r.url.endsWith('.js')&&!r.url.includes('node_modules/')?{...r,url:r.url+sufijo}:r
  },
  load(r,ctx,sig){
   const k=sig(r,ctx)
   if(r!==url(raiz+'borde.js'+sufijo).href)return k
   const fuente=String(k.source).replace(/const piezas=(\[[^\n]*?\])(?=\s*\n)/,(_,arr)=>{
    bordes++
    return 'const piezas='+arr+'.filter(m=>JSON.stringify(m.celdas)!=='+JSON.stringify(JSON.stringify(pie.celdas))+')'+(actual?'.concat(['+JSON.stringify(pie)+'])':'')
   })
   return {...k,source:fuente}
  }})
 try{
  const [geo,motor,borde,tramado]=await Promise.all(['geo.js','motor.js','borde.js','tramado.js'].map(n=>import(raiz+n+sufijo)))
  assert(aplicado>=1)
  assert.equal(bordes,1)
  for(const [i,j] of pie.celdas)assert.equal(borde.bordeCells.has(i*1000+j),actual)
  return{...geo,...motor,...borde,...tramado}
 }finally{reg.deregister()}
}
const puntos=V.calle
function eje(m,lado,d){
 const l=m.path(lado)
 return m.path(lado.map((p,i)=>{
  const u=l.at(l.s[i]-.07),v=l.at(l.s[i]+.07)
  const k=d/m.dist(u,v)
  return [p[0]+(u[1]-v[1])*k,p[1]+(v[0]-u[0])*k]
 }))
}
function banda(m){
 const out=[]
 for(const r of [.275,.57])for(const extra of [.005,.05,.16,.30,.60])for(const signo of [1,-1])for(const velocidad of r>.4?[1.48,1.90]:[1.65,4.2]){
  const f=r+extra,l=eje(m,puntos,f)
  const n=Math.ceil((l.length-1.8)/velocidad*60)
  let p=l.at(signo>0?.45:l.length-1.35),solape=0,error=0,max=0,freno=0,cumbre
  for(let k=1;k<=n;k++){
   const t=.45+(l.length-1.8)*(signo>0?k/n:1-k/n),objetivo=l.at(t)
   const q=m.move(p,objetivo,r,true,[],r>.4),d=m.dist(p,q)
   if(d<.001)freno++
   error=Math.max(error,m.dist(q,objetivo))
   if(m.wall(q,r-.0005,true))solape++
   const pen=d>.001?Math.abs(m.height(q)-m.height(p))/d:0
   if(pen>max){max=pen;cumbre=q.map(red)}
   if(m.dist(q,objetivo)>.25){freno++;break}
   p=q
  }
  out.push({r,extra,signo,velocidad,n,solape,freno,error:red(error),pendiente_max:red(max),cumbre})
 }
 return out
}
function contactos(m){
 const arr=[]
 for(const r of [.275,.57])for(const dir of [1,-1]){
  const l=m.path(dir>0?puntos:V.exterior)
  let n=0,alcance=0,penetracion=0,otras=0,cruce=0
  for(let s=.85;s<l.length-1.30;s+=.10){
   const a=l.at(s-.07),b=l.at(s+.07),x=l.at(s)
   const p=f=>[x[0]+dir*f*(a[1]-b[1])/m.dist(a,b),x[1]+dir*f*(b[0]-a[0])/m.dist(a,b)]
   const origen=p(r+.25)
   if(m.wall(origen,r-.001,true)){otras++;continue}
   n++
   const fin=m.move(origen,p(-1.),r,true,[],r>.4)
   const toque=m.wall(fin,r+.002,true)
   if(toque?.id==='Fueros')alcance++
   if(m.wall(fin,r-.001,true))penetracion++
   if(m.dist(fin,p(-1))<m.dist(fin,p(.5)))cruce++
  }
  arr.push({r,dir,n,alcance,penetracion,otras,cruce})
 }
 return arr
}
function entrar(m,modo){
 let d=m.comienzo();d.lab=true
 let w=new m.World(d),h=createHash('sha256'),cam=createHash('sha256')
 assert(w.configure(false,true))
 let tomar=false,soltar=false,captar=false
 const instantes=[],iniciales=[...d.m]
 let zMax=0,pared=0,precarga=0
 for(let k=0;k<60*24;k++){
  const u={}
  if(modo==='acercarse'&&d.t<2.2)u.y=.7
  if(modo==='ramal'&&d.t>=8&&!tomar&&w.nearby().includes('mula')){
   assert(w.act('mula','tomar').ok);tomar=true
  }
  if(tomar&&d.t>9&&d.t<10)u.x=-.46
  if(tomar&&d.t>11.5&&!soltar){assert(w.act('mula','soltar').ok);soltar=true}
  if(!captar&&w.nearby().includes('grano')){assert(w.act('grano','rastro').ok);captar=true}
  if((d.hilo.vuelo&&!precarga)||k===60*11){
    w=new m.World(m.restore(JSON.parse(JSON.stringify(d))))
    d=w.data;assert(w.configure(false,true));precarga++
  }
  w.step(1/60,u)
  const v=w.camera(1/60,false,false)
  if(m.wall(d.m,.5695,true)||m.wall(d.p,.2745,true))pared++
  h.update(JSON.stringify([d.p,m.height(d.p),d.m,m.height(d.m),d.trail,d.entry,d.s.hechos]))
  cam.update(JSON.stringify(v))
  if(d.trail.length)for(const p of d.trail)zMax=Math.max(zMax,Math.abs(m.height(p)-m.height(d.p)))
  if([1,49,156,320,480,890,1440].includes(k+1))instantes.push({k:k+1,m:d.m,p:d.p,grano:d.trail.length,camara:v.position,z:v.z})
 }
 return{iniciales,instantes,zMax:red(zMax),pared,precarga,tomar,soltar,captar,estado:h.digest('hex'),camara:cam.digest('hex')}
}
function z(m){
 const t=V.calle.map((p,i)=>m.height(p)-V.z_calle[i])
 return {min:red(Math.min(...t)),max:red(Math.max(...t)),n:t.length}
}
async function principal(){
 const out={fecha:'2026-12-14',Hz:60,fuentes:huellas,integrado:todos.length>sin.length}
 for(const [prueba,activo] of [['referencia',false],['ensayo',true]]){
  const m=await cargar(activo),t=out[prueba]={z:z(m),laterales:banda(m),contactos:contactos(m)}
  const mal=t.laterales.filter(p=>p.solape||p.freno||p.error>.001)
  console.log(prueba,t.z,mal.length,'problemas',Math.max(...t.laterales.map(q=>q.pendiente_max)),t.contactos)
  if(activo)console.log(mal.slice(0,3))
  for(const modo of ['quieta','acercarse','ramal'])t[modo]=entrar(m,modo)
 }
 for(const modo of ['quieta','acercarse','ramal']){
  const a=out.referencia[modo],b=out.ensayo[modo]
  console.log(modo,a.estado===b.estado,a.camara===b.camara,b.pared,b.precarga)
  assert.equal(a.estado,b.estado);assert.equal(a.camara,b.camara)
 }
 for(const n of fuentes)assert.equal(sha(n),huellas[n],'Se modificó '+n)
 if(process.argv.includes('--guardar'))writeFileSync(url('Motor.json'),JSON.stringify(out,null,1)+'\n')
}
if(import.meta.main)await principal()
