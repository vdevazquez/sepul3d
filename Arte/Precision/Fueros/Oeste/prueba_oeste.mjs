/** Dispositivo local de ensayos de contacto, sin alterar archivos comunes. Node 24. */
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import muros from './mobiliario_fuerosoeste.json' with {type:'json'}
import V from './Perfil.json' with {type:'json'}
import oriente from '../Perfil.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const raiz='../../../../PrototipoWeb/',corpus=raiz+'contornos.json',todos=JSON.parse(leer(corpus))
const sin=todos.filter(p=>p.id!=='FuerosOeste'),con=[...sin,...muros]
const patch=existsSync(url('./PieOeste.json'))? JSON.parse(leer('./PieOeste.json')) : null
const archivos=['mobiliario_fuerosoeste.json','Perfil.json','prueba_oeste.mjs','../../../Nube/suelo2025.json','../PieFueros.json',...['geo.js','borde.js','contornos.json'].map(n=>raiz+n),...(patch?['PieOeste.json']:[])]
const huellas=Object.fromEntries(archivos.map(n=>[n,sha(n)])),red=n=>+n.toFixed(6)
const report={fecha:'2026-12-14',Hz:60,fuentes:huellas,integrado:todos.length>sin.length}
async function cargar(modo){
 let aplicado=0,bordes=0
 const sufijo='?oeste'+modo
 const reg=registerHooks({
  resolve(nombre,ctx,sig){
   const r=sig(nombre,ctx)
   if(!ctx.parentURL?.endsWith(sufijo))return r
   if(r.url===url(corpus).href){aplicado++;return {...r,url:'data:application/json,'+encodeURIComponent(JSON.stringify(modo===0?sin:con)),format:'json'}}
   return r.url.endsWith('.js')&&!r.url.includes('node_modules/')?{...r,url:r.url+sufijo}:r
  },
  load(r,ctx,sig){
   const k=sig(r,ctx)
   if(!patch||r!==url(raiz+'borde.js'+sufijo).href)return k
   const fuente=String(k.source).replace(/const piezas=(\[[^\n]*?\])(?=\s*\n)/,(_,arr)=>{
    bordes++
    return 'const piezas='+arr+'.filter(m=>JSON.stringify(m.celdas)!=='+JSON.stringify(JSON.stringify(patch.celdas))+')'+(modo===2?'.concat(['+JSON.stringify(patch)+'])':'')
   })
   return {...k,source:fuente}
  }})
 try{
  const [geo,borde]=await Promise.all(['geo.js','borde.js'].map(n=>import(raiz+n+sufijo)))
  assert(aplicado>=1)
  assert.equal(bordes,patch?1:0)
  return{...geo,...borde}
 }finally{reg.deregister()}
}
const puntos=[...V.calle,...oriente.calle.slice(1,12)]
function paralela(m,lado,d){
 const l=m.path(lado)
 return m.path(lado.map((p,i)=>{
  const u=l.at(l.s[i]-.07),v=l.at(l.s[i]+.07)
  const k=d/m.dist(u,v)
  return [p[0]+(u[1]-v[1])*k,p[1]+(v[0]-u[0])*k]
 }))
}
function pasada(m,l,r,signo,velocidad,a,b,lab=true){
 const n=Math.ceil((l.length-a-b)/velocidad*60)
 let p=l.at(signo>0?a:l.length-b),solape=0,error=0,max=0,freno=0,cumbre,nt=0,pico=0
 for(let k=1;k<=n;k++){
  const t=a+(l.length-a-b)*(signo>0?k/n:1-k/n),objetivo=l.at(t)
  const q=m.move(p,objetivo,r,lab,[],r>.4),d=m.dist(p,q);nt++
  if(d<.001)freno++
  error=Math.max(error,m.dist(q,objetivo))
  if(m.wall(q,r-.0005,lab))solape++
  const dy=Math.abs(m.height(q)-m.height(p)),pen=d>.001?dy/d:0
  if(pen>max){max=pen;cumbre=q.map(red)}
  pico=Math.max(pico,dy)
  if(m.dist(q,objetivo)>.11)break
  p=q
 }
 return {r,signo,velocidad,n,nt,solape,freno,error:red(error),pendiente_max:red(max),cumbre,salto_max:red(pico)}
}
function banda(m){
 const out=[]
 for(const r of [.275,.57])for(const extra of [.005,.05,.25,.60])for(const signo of [1,-1])for(const velocidad of r>.4?[1.48,1.90]:[1.65,4.2]){
  const l=paralela(m,puntos,r+extra)
  out.push({...pasada(m,l,r,signo,velocidad,.065,.45),extra})
 }
 return out
}
function contactos(m){
 const arr=[]
 for(const r of [.275,.57])for(const dir of [1,-1]){
  const l=m.path(dir>0?V.calle:V.exterior)
  let n=0,alcance=0,penetracion=0,otras=0,cruce=0
  for(let s=.17;s<l.length-.05;s+=.18){
   const a=l.at(s-.07),b=l.at(s+.07),x=l.at(s)
   const p=f=>[x[0]+dir*f*(a[1]-b[1])/m.dist(a,b),x[1]+dir*f*(b[0]-a[0])/m.dist(a,b)]
   const origen=p(r+.25)
   if(m.wall(origen,r-.001,true)){otras++;continue}
   n++
   const fin=m.move(origen,p(-1.25),r,true,[],r>.4)
   const toque=m.wall(fin,r+.002,true)
   if(['FuerosOeste','Fueros'].includes(toque?.id))alcance++
   if(m.wall(fin,r-.001,true))penetracion++
   if(m.dist(fin,p(-1.25))<m.dist(fin,p(.5)))cruce++
  }
  arr.push({r,dir,n,alcance,penetracion,otras,cruce})
 }
 return arr
}
function caminos(m){
 const out=[]
 for(const id of ['35913295','1080409808','292739206','1080409809']){
   const p=m.roads.find(q=>q[5]===id)[2]
   const l=m.path(id==='35913295'?p.slice(-19,-8):p)
   let libre=Infinity,muros=0
   for(let k=0;k<=l.length;k+=.06){
    const hit=m.wall(l.at(k),.57,true)
    if(hit)muros++
    if(hit?.id==='FuerosOeste')libre=Math.min(hit.d,libre)
   }
   assert(libre===Infinity)
   for(const signo of [-1,1])for(const r of (id==='1080409809'?[.275]:[.275,.57])){
    out.push({id,muros,...pasada(m,l,r,signo,1.65,.03,.03)})
   }
 }
 return out
}
for(const [nombre,modo]of [['referencia',0],['pretil',1],...(patch?[['terreno',2]]:[])]){
 const m=await cargar(modo)
 const q=report[nombre]={laterales:banda(m),caminos:caminos(m),transversales:contactos(m)}
 const fallas=(v)=>v.filter(g=>g.freno||g.error>.001||g.solape)
 console.log(nombre,'laterales',fallas(q.laterales).length,'máximo',Math.max(...q.laterales.map(v=>v.pendiente_max)),'caminos',fallas(q.caminos).length,q.transversales)
}
for(const p of archivos)assert.equal(sha(p),huellas[p])
if(process.argv.includes('--guardar'))writeFileSync(url('Motor.json'),JSON.stringify(report,null,1)+'\n')
