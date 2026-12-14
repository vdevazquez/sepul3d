// Cámara al salir de la esquina de 0396 por la escalera lateral 292739246.
// Verificar que la prueba no depende del alta del contorno en el catálogo.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import candidate from './Pilar0396_estudio.json' with {type:'json'}
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),modo=process.argv[2]
assert(['antes','propuesta','real'].includes(modo))
const geo=url('../../PrototipoWeb/geo.js').href
const cont=JSON.parse(file('../../PrototipoWeb/contornos.json'))
const same=item=>candidate.some(q=>Math.hypot(item.puntos[0][0]-q.puntos[0][0],item.puntos[0][1]-q.puntos[0][1])<.001)
let hooks
if(modo!=='real'){
 const filtered=cont.filter(a=>!same(a))
 if(modo==='propuesta')filtered.push(...candidate.map(t=>({...t,id:'Salvador'})))
 hooks=registerHooks({load(path,context,next){
  const res=next(path,context)
  if(path!==geo)return res
  const src=Buffer.from(res.source).toString('utf8')
  const key='contornos.forEach('
  assert(src.includes(key))
  const initial='contornos.splice(0,contornos.length,...'+JSON.stringify(filtered)+')\n'
  return {...res,source:src.replace(key,initial+key)}
 }})
}
const {World,spawn,C,bearing}=await import('../../PrototipoWeb/motor.js')
const {height,path,roads,dist}=await import(geo)
if(hooks)hooks.deregister()
const dt=1/C.simulacionHz
const route=id=>roads.find(d=>+d[5]===id)[2]
const lines={portico:path(route(222653974).slice(2,5)),escalera_lateral:path(route(292739246).slice(0,3)),paso_oeste:path(route(222653974).slice(4,6))}
const out={node:process.version,nativo:cont.filter(same).length===candidate.length,escenas:[]}
for(const [nombre,line] of Object.entries(lines))for(const sentido of [1,-1])for(const suave of [false,true]){
 const st=spawn()
 st.lab=true;st.entry=-1;st.p=line.at(sentido===1?0:line.length)
 st.yaw=st.a=bearing(st.p,line.at(sentido===1?2:line.length-2))
 const w=new World(st)
 assert(w.configure(false,true));w.updateNPCs();w.startWalk(line,sentido)
 let prev=null,maxd=0,k=0
 const rows=[]
 for(let j=0;j<8000;j++){
  w.step(dt,{})
  const p=w.data.p,cam=w.camera(dt,false,suave)
  if(prev)maxd=Math.max(maxd,Math.hypot(dist(prev.position,cam.position),cam.z-prev.z))
  const m=line.near(p).m
  if(Math.hypot(p[0]+98.46,p[1]-44.35)<7.5)rows.push([m,...p,height(p),...cam.position,cam.z,cam.yaw,cam.pitch].map(v=>+v.toFixed(7)))
  prev=cam;k++
  if(!w.follow)break
 }
 out.escenas.push({nombre,sentido,suave,fin:w.info.startsWith('Fin'),pasos:k,muestras:rows.length,cambio_max_m:+maxd.toFixed(7),rows})
}
writeFileSync(1,JSON.stringify(out))
