// Poses de cámara reales en las dos marchas guiadas. No se toca el motor ni la partida.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {registerHooks} from 'node:module'
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const WEB='../../../../PrototipoWeb/'
const estudio=process.argv.includes('--estudio')||process.argv.includes('--nativo')
const nativo=process.argv.includes('--nativo')
const solo=process.argv.includes('--solo-cierre')||nativo
const nombres=solo?['Cierre']:['Cierre','Patio']
const fichero=nativo?'./Cierre/Vistas_nativo.json':estudio?(solo?'./Cierre/Vistas_estudio.json':'./Vistas_estudio.json'):'./Vistas.json'
const agregar=estudio?nombres.flatMap(id=>JSON.parse(file('./prismas_'+id.toLowerCase()+'.json')).map(p=>({...p,id}))):[]
const ruta=WEB+'contornos.json'
if(nativo){
 const activos=JSON.parse(file(ruta)).filter(e=>e.id==='Cierre')
 assert.equal(activos.length,agregar.length)
 for(const [j,p]of activos.entries()){
   assert.deepEqual(p.puntos,agregar[j].puntos)
   for(const k of ['Zinferior','Zsuperior'])assert.equal(p[k],agregar[j][k])
 }
}else registerHooks({load(path,context,next){
  if(path!==url(ruta).href)return next(path,context)
  const base=JSON.parse(file(ruta)).filter(e=>!nombres.includes(e.id))
  return {format:'json',source:JSON.stringify([...base,...agregar]),shortCircuit:true}
}})
const {World,spawn,C,bearing}=await import(WEB+'motor.js')
const {hill,height,wall,arranqueSubida,dist,closest}=await import(WEB+'geo.js')
const bordes=agregar.flatMap(p=>p.puntos.map((a,i)=>[a,p.puntos[(i+1)%p.puntos.length],p.Zinferior,p.Zsuperior,p.elemento]))
function distancia(p,bajo,alto,r){
  let delta=1e6,item=''
  for(const [a,b,z0,z1,id]of bordes){
    if(alto<z0||bajo>z1)continue
    const d=dist(closest(p,a,b),p)-r
    if(d<delta){delta=d;item=id}
  }
  return {libre_m:red(delta),obstaculo:item}
}
const fuentes=['motor.js','geo.js','borde.js','control.json','contornos.json'].map(f=>WEB+f)
const sha=Object.fromEntries(fuentes.map(f=>[f,hash(f)]))
const dt=1/C.simulacionHz,red=x=>+x.toFixed(7)
function marcha(sentido,primera,suave){
  const d=spawn()
  d.lab=true;d.entry=-1
  d.p=sentido===1?arranqueSubida.slice():hill.at(hill.length-.30)
  d.a=d.yaw=sentido===1?-1.145:bearing(d.p,hill.at(hill.length-2))
  const w=new World(d)
  assert(w.configure(false,true));w.updateNPCs()
  w.startWalk(hill,sentido)
  let actor={libre_m:1e6},ojo={libre_m:1e6}
  const filas=[],chk=createHash('sha256')
  let contactos=0,baja=0,zprev=height(d.p),cam0=null,pasos=0,maxdz=0,maxdc=0
  for(let i=0;i<8000;i++){
    w.step(dt,{})
    const p=w.data.p,cam=w.camera(dt,primera,suave),zh=height(p),s=hill.near(p).m
    if(primera){assert(Math.abs(cam.z-zh-1.65)<1.e-6);assert(dist(cam.position,p)<1.e-6)}
    if(wall(p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z))contactos++
    if(cam.z<height(cam.position)+.12)baja++
    if(cam0)maxdc=Math.max(maxdc,Math.hypot(dist(cam.position,cam0.position),cam.z-cam0.z))
    maxdz=Math.max(maxdz,Math.abs(zh-zprev))
    if(estudio){
      const ac=distancia(p,zh,zh+1.84,C.radioElvira),oj=distancia(cam.position,cam.z-.13,cam.z+.19,.12)
      if(ac.libre_m<actor.libre_m)actor={...ac,pk:red(s),paso:i}
      if(oj.libre_m<ojo.libre_m)ojo={...oj,pk:red(s),paso:i}
    }
    const pose=[...cam.position,cam.z,cam.yaw,-cam.pitch].map(red)
    filas.push({paso:i,pk_m:red(s),pose,protagonista:[...p,zh].map(red)})
    chk.update(JSON.stringify(pose))
    zprev=zh;cam0=cam;pasos++
    if(!w.follow)break
  }
  assert(w.info.startsWith('Fin'))
  const marcas=[]
  for(let t=0;t<hill.length;t+=2)marcas.push(t)
  marcas.push(hill.length)
  const estaciones=marcas.map((pk,i)=>{
    const fila=filas.reduce((a,b)=>Math.abs(a.pk_m-pk)<Math.abs(b.pk_m-pk)?a:b)
    return {id:(primera?'P':'H')+(sentido===1?'I':'V')+String(i).padStart(2,'0'),nominal_m:red(pk),...fila}
  })
  return {sentido,primera,suave,...(estudio?{actor,ojo}:{}),pasos,contactos,baja,maxdz:red(maxdz),maxdc:red(maxdc),sha256_poses:chk.digest('hex'),estaciones:suave?[]:estaciones}
}
const recorridos=[]
for(const primera of [true,false])for(const sentido of [1,-1])for(const suave of [false,true])recorridos.push(marcha(sentido,primera,suave))
const salida={fuentes:sha,node:process.version,eje:292662915,fovVertical:C.fovVertical,altura:C.ojo,hz:C.simulacionHz,
   metodo:'Cámara del motor en las dos marchas nativas, en primera persona a 1,65 m y en tercera persona. Los puntos representan el instante más cercano a cada distancia objetivo. Se omiten coches y se incluyen árboles en la colisión.',
   recorridos}
for(const f of fuentes)assert.equal(hash(f),sha[f])
console.log('Marchas, pasos, contactos y cámaras bajo el margen',recorridos.length,...['pasos','contactos','baja'].map(k=>recorridos.reduce((a,r)=>a+r[k],0)))
if(estudio){
 const ref=JSON.parse(file('./Vistas.json'))
 salida.nuevos_prismas=agregar.length
 salida.cambios_de_trayectoria=recorridos.filter((q,i)=>q.sha256_poses!==ref.recorridos[i].sha256_poses).length
 salida.minimos_m=Object.fromEntries(['actor','ojo'].map(k=>[k,Math.min(...recorridos.map(r=>r[k].libre_m))]))
 console.log('Prismas, diferencias, distancias libres',agregar.length,salida.cambios_de_trayectoria,salida.minimos_m)
}
if(process.argv.includes('--comprobar')){
 const previo=JSON.parse(file(nativo?'./Cierre/Vistas_estudio.json':fichero))
 for(const [i,r] of recorridos.entries())assert.equal(r.sha256_poses,previo.recorridos[i].sha256_poses)
 console.log('Las ocho firmas coinciden con la serie guardada')
}
if(process.argv.includes('--guardar'))writeFileSync(url(fichero),JSON.stringify(salida,null,1)+'\n')
