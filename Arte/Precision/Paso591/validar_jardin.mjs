// Dos cargas aisladas del mismo motor. No se escribe en el juego ni en las partidas.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import jardin from './mobiliario_jardin.json' with {type:'json'}
import perfil from './Perfil.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const raiz='../../../PrototipoWeb/',corpus=raiz+'contornos.json',todos=JSON.parse(leer(corpus))
const sin=todos.filter(p=>p.id!=='Jardin'),con=[...sin,...jardin]
const fuentes=['mobiliario_jardin.json','Perfil.json','Jardin_ensayo.glb','J01.json','jardin.js','validar_jardin.mjs','../../../Pruebas/reproducir.js','../../Nube/suelo2025.json',...['geo.js','borde.js','transeuntes.js','turno.js','motor.js','mision.js','control.json','contornos.json'].map(n=>raiz+n)]
const huellas=Object.fromEntries(fuentes.map(n=>[n,sha(n)]))
const dt=1/60,red=n=>+n.toFixed(6)
async function cargar(actual){
 let aplicado=0
 const sufijo=actual?'?ensayo_jardin':'?referencia_jardin'
 const reg=registerHooks({
  resolve(nombre,ctx,sig){
   const r=sig(nombre,ctx)
   if(!ctx.parentURL?.endsWith(sufijo))return r
   if(r.url===url(corpus).href){aplicado++;return {...r,url:'data:application/json,'+encodeURIComponent(JSON.stringify(actual?con:sin)),format:'json'}}
   return r.url.endsWith('.js')?{...r,url:r.url+sufijo}:r
  }})
 try{
  const [geo,motor]=await Promise.all(['geo.js','motor.js'].map(n=>import(raiz+n+sufijo)))
  assert.equal(aplicado,1)
  return{...geo,...motor}
 }finally{reg.deregister()}
}
const perfilBorde=perfil.ensayo.calle
function recorrido(m,modo){
 const w=new m.World(),d=w.data,persona=createHash('sha256'),camara=createHash('sha256')
 d.lab=true;d.entry=8.24;d.m=m.main.at(d.entry);d.ma=1.28
 assert(w.configure(false,true));w.updateNPCs();w.startWalk(m.main)
 const controles={},especiales=[]
 let cuerda=0
 const local=(nombre,p,r,z=undefined)=>{
   if(!p||p[1]<76||p[1]>98)return
   const k=controles[nombre]??={n:0,margenMin:Infinity,contactos:0,enMuro:0}
   k.n++
   const contact=m.wall(p,r-.0005,true,z)
   if(contact)k.contactos++
   if(contact?.id==='Jardin')k.enMuro++
   const a=Math.min(...jardin.flatMap(({puntos})=>puntos.map((v,i)=>m.dist(p,m.closest(p,v,puntos[(i+1)%puntos.length])))))
   k.margenMin=Math.min(k.margenMin,red(a-r))
 }
 for(let i=0;i<12000;i++){
  if(i===55||(modo==='ruta'&&i===2820))assert(w.act('mula',i===55?'tomar':'soltar').ok)
  w.step(dt,i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{})
  const vista=w.camera(dt,false,false)
  for(const [nombre,p,radio,h]of[['Elvira',d.p,.275],['Mula',d.m,.57],['Lope',w.pos.lope,.257],['Cámara',vista.position,.05,vista.z]])local(nombre,p,radio,h)
  if(d.s.ramal)cuerda=Math.max(cuerda,m.dist(d.p,d.m))
  persona.update(JSON.stringify([d.p,m.height(d.p),d.m,m.height(d.m),w.pos.lope,m.height(w.pos.lope)]))
  camara.update(JSON.stringify(vista))
  if([5580,6000,6270,6447].includes(i+1))especiales.push({paso:i+1,xy:d.p,vista})
  if(!w.follow)return{pasos:i+1,estado:w.info,ramal:d.s.ramal,cuerda:red(cuerda),controles,especiales,personas_sha256:persona.digest('hex'),camara_sha256:camara.digest('hex')}
 }
 throw Error('Se agotó el recorrido')
}
function banda(m){
 const out=[]
 const l=m.path(perfilBorde),u=perfilBorde[0],v=perfilBorde.at(-1)
 const a=(v[1]-u[1])/m.dist(u,v),b=(u[0]-v[0])/m.dist(u,v)
 const andar=(t,f)=>{const x=l.at(t);return[x[0]+f*a,x[1]+f*b]}
 for(const r of [.275,.57])for(const extra of [.005,.025,.06,.12,.20,.3])for(const signo of [1,-1]){
  const f=r+extra,n=750
  let p=andar(signo>0?.4:l.length-.4,f),solape=0,error=0,alto=0,max=0,freno=0
  for(let k=1;k<=n;k++){
   const t=.4+(l.length-.8)*(signo>0?k/n:1-k/n),objetivo=andar(t,f)
   const q=m.move(p,objetivo,r,true,[],r>.4)
   const d=m.dist(p,q)
   if(d<.001)freno++
   error=Math.max(error,m.dist(q,objetivo))
   if(m.wall(q,r-.0005,true))solape++
   if(d>.001)max=Math.max(max,Math.abs(m.height(q)-m.height(p))/d)
   p=q
  }
  out.push({r,extra,signo,solape,freno,error:red(error),pendiente_max:red(max)})
 }
 return out
}
function contactos(m){
 const l=m.path(perfilBorde),arr=[]
 for(const r of [.275,.57])for(const dir of [1,-1]){
  let n=0,alcance=0,penetracion=0,otras=0
  for(let s=1;s<l.length-.45;s+=.10){
   const a=l.at(s-.01),b=l.at(s+.01),x=l.at(s)
   const p=f=>[x[0]+dir*f*(b[1]-a[1])/m.dist(a,b),x[1]+dir*f*(a[0]-b[0])/m.dist(a,b)]
   const origen=p(r+.25+(dir<0?.345:0))
   if(m.wall(origen,r-.001,true)){otras++;continue}
   n++
   const fin=m.move(origen,p(-1.),r,true,[],r>.4)
   const toque=m.wall(fin,r+.002,true)
   if(toque?.id==='Jardin')alcance++
   if(m.wall(fin,r-.001,true))penetracion++
  }
  arr.push({r,dir,n,alcance,penetracion,otras})
 }
 return arr
}
const out={fecha:'2026-12-14',Hz:60,fuentes:huellas,integrado:todos.length>sin.length}
for(const [prueba,activo] of [['referencia',false],['ensayo',true]]){
 const m=await cargar(activo),t=out[prueba]={laterales:banda(m),contactos:contactos(m)}
 console.log(prueba,t.laterales.filter(p=>p.solape||p.freno||p.error>.001),t.contactos)
 for(const modo of ['ruta','conMula']){
  t[modo]=recorrido(m,modo)
  const {pasos,estado,controles}=t[modo]
  console.log(modo,pasos,estado,controles)
 }
}
for(const nombre of ['ruta','conMula'])for(const k of ['personas_sha256','camara_sha256'])console.log(nombre,k,out.referencia[nombre][k]===out.ensayo[nombre][k])
for(const n of fuentes)assert.equal(sha(n),huellas[n],'Se modificó '+n)
if(process.argv.includes('--guardar'))writeFileSync(url('MotorJardin.json'),JSON.stringify(out,null,1)+'\n')
