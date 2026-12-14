// Muestras de paso solo en franjas con apoyo LiDAR por el camino inferior.
// No se da de alta una calle nueva ni se añade ninguna trayectoria al juego.
import {spawn,World,bearing,C} from '../../PrototipoWeb/motor.js'
import {height,wall,path,dist} from '../../PrototipoWeb/geo.js'
import medida from './medicion_lateral.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const src=['./medicion_lateral.json','./Calle_inferior_estudio.json','../../PrototipoWeb/geo.js','../../PrototipoWeb/borde.js','../../PrototipoWeb/motor.js','../../PrototipoWeb/contornos.json','../Nube/suelo2025.json']
const sha=Object.fromEntries(src.map(s=>[s,hash(s)]))
const dt=1/C.simulacionHz,round=x=>+x.toFixed(7)
const [a,b]=medida.xy_juego.slice(-2),u=b.map((x,i)=>(x-a[i])/dist(a,b)),v=[-u[1],u[0]]
const {P,T,N}=medida
const vcd=(s,e)=>a.map((x,i)=>x+s*u[i]+e*v[i])
const vcp=(s,e)=>P.map((x,i)=>x+s*T[i]+e*N[i])
function trial(corte,inicio,fin,lateral,dir,running,guia=false,suave=false){
 const fn=corte==='eje'?vcd:vcp
 let from=fn(inicio,lateral),to=fn(fin,lateral)
 if(dir===-1)[from,to]=[to,from]
 const line=path([from,to]);const d=spawn()
 d.lab=true;d.entry=-1;d.p=from;d.yaw=d.a=bearing(from,to)
 const w=new World(d)
 assert(w.configure(false,true));w.updateNPCs()
 if(guia)w.startWalk(line,1)
 let prev=null,z=height(from),h0=z,inc=0,cam=0,contactos=0,margen=0,j=0,k=0
 const rows=[]
 for(let i=0;i<1800;i++){
  w.step(dt,guia?{}:{y:1,run:running})
  const p=w.data.p,q=height(p),r=w.camera(dt,false,suave)
  if(wall(p,C.radioElvira-.0005,true)||wall(r.position,.12,true,r.z))contactos++
  if(r.z<height(r.position)+.12)margen++
  inc=Math.max(inc,Math.abs(q-z))
  if(prev)cam=Math.max(cam,Math.hypot(dist(prev.position,r.position),prev.z-r.z))
  rows.push([...p,q,...r.position,r.z].map(round))
  z=q;prev=r;j++
  k=w.speed<.0001?k+1:0
  if(guia?!w.follow:line.near(p).m>=line.length-1e-5)break
  if(k>20)break
 }
 const finOk=guia?w.info.startsWith('Fin'):line.near(w.data.p).m>=line.length-1e-5
 return {corte,inicio,fin,lateral,dir,running,guia,suave,hecha:finOk,contactos,margen,pasos:j,z_inicio_m:round(h0),z_fin_m:round(z),salto_vertical_m:round(inc),camara_max_m:round(cam),rows}
}
const registros=[]
const t0=performance.now()
for(const dir of [1,-1]){
 for(const suave of [false,true])registros.push(trial('eje',.84,7.25,0,dir,false,true,suave))
 for(const run of [false,true]){
  registros.push(trial('eje',.84,7.25,0,dir,run))
  for(const off of [-.20,-.10,.10,.20])registros.push(trial('eje',.92,4.1,off,dir,run))
  for(const e of [3.70,3.85])registros.push(trial('sección',19.,25.31,e,dir,run))
 }
}
const elapsed=performance.now()-t0
const filas=registros.map(r=>{const f=r.rows;delete r.rows;return f})
const total=k=>registros.reduce((a,t)=>a+t[k],0)
const out={node:process.version,sha,hz:C.simulacionHz,radio_m:C.radioElvira,metodo:'Marcha automática y manual a 60 Hz en segmentos del último tramo recto de 292739246. Dos secciones de control del nivel bajo se recorren con avance manual. Estas secciones no se incorporan al juego. La petición de carrera respeta los límites de velocidad de las escaleras. Coches desactivados, arbolado y arquitectura activados.',n:registros.length,pasos:total('pasos'),sin_acabar:registros.filter(q=>!q.hecha).length,toques:total('contactos'),camara_bajo_margen:total('margen'),salto_max_m:Math.max(...registros.map(q=>q.salto_vertical_m)),cambio_max_camara_m:Math.max(...registros.map(q=>q.camara_max_m)),ms_cpu_paso_con_registro:round(elapsed/total('pasos')),registros}
for(const v of src)assert.equal(hash(v),sha[v])
await new Promise(ok=>process.stdout.write(JSON.stringify({out,filas}),ok))
