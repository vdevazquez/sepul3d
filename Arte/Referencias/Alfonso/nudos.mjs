// Geometría Three.js sin WebGL. Se ensayan los GLB reales y las posiciones del motor.
// El banco de Margen permite adelantar la prueba en memoria antes de publicar el plano.
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {strict as assert} from 'node:assert'
import {GLTFLoader} from '../../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import * as T from '../../../PrototipoWeb/node_modules/three/build/three.module.js'
const rel=p=>new URL(p,import.meta.url),web=p=>rel('../../../PrototipoWeb/'+p)
const inicio=process.argv.includes('--anterior')
const enlace=inicio?null:await import('../../Subida/Ladera/banco.mjs')
const M=await import(web('motor.js')),G=await import(web('geo.js'))
const {persona,mula,objeto,sueloVisual,detalleFiguras}=await import(web('figuras.js'))
const {pisadas,situar}=await import(web('pisadas.js'))
const {World,C,bearing}=M,{dist,places,pasoLab:via,closest}=G
const prismas=id=>JSON.parse(read(rel(id==='Curva'?'Prismas.json':'PrismasPeana.json')))
const sum=p=>createHash('sha256').update(read(p)).digest('hex')
const hash=a=>createHash('sha256').update(JSON.stringify(a,(k,v)=>typeof v==='number'?+v.toFixed(7):v)).digest('hex')
const vector=()=>new T.Vector3(),v3=([x,y],z)=>new T.Vector3(x,z,-y)
const par=o=>[o.x,-o.z]
const cam=new T.PerspectiveCamera(C.fovVertical,16/9,.052,740)
const pisos=[['elvira',2],['mula',4]]
const estados=['01_Antes_de_la_queja','02_Antes_del_pacto','03_Tras_acusar_por_el_aro','05_Camino_del_Trigo'].map(k=>'Mision/Partidas/'+k).concat(['Porte/Maniobras/cargarS1','Porte/Maniobras/cargarS2'])
function fichero(nombre){return rel('../../../Pruebas/'+nombre+'.json')}
const leer=n=>JSON.parse(read(fichero(n)))
const dir=process.env.CONTROL_ALFONSO?pathToFileURL(process.env.CONTROL_ALFONSO+'/'):rel('../')
const lotes={}
for(const id of ['Curva','Peana']){
 const f=new URL(id+'_ensayo.glb',dir),b=read(f)
 const {scene}=await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')
 scene.updateMatrixWorld(true)
 const totales=[]
 scene.traverse(o=>{if(o.isMesh){o.material.side=T.DoubleSide;totales.push(o.geometry.index.count/3)}})
 const ring=prismas(id)
 const pol=ring.map(q=>q.puntos)
 if(!inicio)assert.deepEqual(enlace.lotesActivos.find(l=>l.id===id).nuevas.map(x=>x.p),pol)
 lotes[id]={scene,pol,sha:sum(f),n:totales.reduce((a,b)=>a+b,0)}
}
function cerca(p,poligono=lotes.Peana.pol[0]){
 let r=Infinity,fuera=false
 for(let i=0;i<poligono.length;i++){
    const a=poligono[i],b=poligono[(i+1)%poligono.length]
    if((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])<0)fuera=true
    r=Math.min(r,dist(p,closest(p,a,b)))
 }
 return fuera?r:-r
}
function modelos(){
 const nodes={elvira:persona('elvira'),mula:mula(),carro:objeto('corral')}
 for(const o of Object.values(nodes))detalleFiguras(o,true)
 return {nodes,apoyo:pisadas(nodes)}
}
const eje=places.corral,angulo=Math.PI
function colocarCarro(nodes,d){
 const o=nodes.carro,s=d.s,abierto=s.intrusion||s.permiso||s.pacto||s.reparacionTardia
 o.userData.animate(d.t,0,Object.values(s.sacos).filter(x=>x==='corral').length,abierto,situar(o,eje,angulo),s.sacos)
 o.updateWorldMatrix(true,true)
 const postes=[]
 for(const x of [-.687,.687])for(const z of [-.47,.47]){
   const muestras=[.6335,1.053,1.4725].map(y=>o.localToWorld(new T.Vector3(x,y,z)))
   postes.push({centro:muestras[1].toArray(),margen_XY_m:Math.min(...muestras.map(v=>cerca(par(v))))-.051})
 }
 const p=vector()
 let n=0,minimo=Infinity
 o.traverseVisible(q=>{
  if(!q.isMesh)return
  const a=q.geometry.attributes.position
  for(let i=0;i<a.count;i++){p.fromBufferAttribute(a,i).applyMatrix4(q.matrixWorld);n++;minimo=Math.min(minimo,cerca(par(p)))}
 })
 return {abierto:!!abierto,postes,vertices:n,margen_XY_m:minimo}
}
function situarCamara(v){
 cam.position.copy(v3(v.position,v.z))
 cam.rotation.set(-v.pitch,-v.yaw,0,'YXZ')
 cam.updateMatrixWorld(true)
}
const ray=new T.Raycaster()
function visual(medir,tag,p) {
 const ndc=p.clone().project(cam)
 const d=medir[tag]??={rayos:0,en_cuadro:0,ocultos_en_cuadro:0,ocultos_fuera:0}
 let dentro=Math.abs(ndc.x)<=1&&Math.abs(ndc.y)<=1&&Math.abs(ndc.z)<=1
 d.rayos++;if(dentro)d.en_cuadro++
 const v=p.clone().sub(cam.position);ray.far=v.length()-.001
 if(ray.far<=0)return
 ray.set(cam.position,v.normalize())
 if(Object.values(lotes).some(l=>ray.intersectObject(l.scene,true).length)){
   if(dentro)d.ocultos_en_cuadro++;else d.ocultos_fuera++
 }
}
function tocar(p){
 const z=sueloVisual(par(p))
 return p.y-z
}
function apoyos(o,medir,k){
 const res=medir[k]??={n:0,contactos:0,sondas:0,maximo_desfase_m:0,menor_separacion_peana_XY_m:Infinity}
 const v=vector()
 for(const pie of o.userData.apoyos){
  res.n++
  if(pie.userData.vuelo>1e-6)continue
  res.contactos++
  const a=pie.geometry.attributes.position,n=pie.userData.n
  const origen=pie.getWorldPosition(vector())
  let bajo=Infinity
  function punto(q){
   res.sondas++
   bajo=Math.min(bajo,tocar(q))
   res.menor_separacion_peana_XY_m=Math.min(res.menor_separacion_peana_XY_m,cerca(par(q)))
  }
  punto(origen)
  for(let j=0;j<n;j++){
   punto(v.fromBufferAttribute(a,j).applyMatrix4(pie.matrixWorld))
   const u=(j+1)%n
   punto(v.set(.5*(a.getX(j)+a.getX(u)),0,.5*(a.getZ(j)+a.getZ(u))).applyMatrix4(pie.matrixWorld))
  }
  if(pie.userData.testigoMundo)punto(v.fromArray(pie.userData.testigoMundo))
  assert(Number.isFinite(bajo))
  res.maximo_desfase_m=Math.max(res.maximo_desfase_m,Math.abs(bajo))
 }
}
function cuadro(w,fig,r){
 const d=w.data,{nodes,apoyo}=fig
 apoyo.avanzar(w)
 const m=dist(d.p,d.m)<=44
 for(const [k,n] of pisos)if(k==='elvira'||m){
  const o=nodes[k]
  o.updateWorldMatrix(true,true)
  assert.equal(o.userData.apoyos.length,n)
  apoyos(o,r.apoyos,k)
 }
 const v=w.camera(r.dt)
 situarCamara(v)
 visual(r.visuales,'centro_elvira',v3(d.p,sueloVisual(d.p)+1.2))
 visual(r.visuales,'rostro_elvira',v3(d.p,sueloVisual(d.p)+1.63))
 if(m)visual(r.visuales,'mula',v3(d.m,sueloVisual(d.m)+1.35))
 if(dist(d.p,eje)<43){
   visual(r.visuales,'carro',v3(eje,sueloVisual(eje)+1.04))
   for(const p of r.carro.postes)visual(r.visuales,'postes',vector().fromArray(p.centro))
 }
 r.firma.push([d.p,d.m,d.a,d.ma,d.yaw,d.t,d.s.sacos,v.position,v.z,v.pitch,v.yaw])
}
function base(n,w,fig,dt){
 return {nombre:n,dt,ajuste:!!w.ajustePlano,carro:colocarCarro(fig.nodes,w.data),visuales:{},apoyos:{},firma:[]}
}
function cerrar(r){
 r.cuadros=r.firma.length;r.huella=hash(r.firma);delete r.firma
 return r
}
function control(nombre){
 const anterior=leer(nombre),w=new World(structuredClone(anterior)),fig=modelos()
 const r=base(nombre,w,fig,0)
 cuadro(w,fig,r)
 r.sha_partida=sum(fichero(nombre))
 for(const k of ['p','m','s'])assert.deepEqual(w.data[k],anterior[k])
 r.p=w.data.p;r.m=w.data.m;r.acceso=w.nearby()
 return cerrar(r)
}
function marcha(dir){
 const d=leer(estados[3]),fig=modelos()
 d.lab=true;d.entry=-1;d.t=0;d.s.ramal=true;delete d.paseo;delete d.rondaLope
 const a=dir>0?141:181.5,b=dir>0?182:141
 d.p=via.at(a);d.a=d.yaw=bearing(d.p,via.at(a+dir*2))
 d.m=via.at(a-dir*(dir>0?1.8:1.9));d.ma=d.yaw
 const w=new World(d),r=base(dir===1?'ida':'vuelta',w,fig,1/60)
 w.startWalk(via,dir,1.65,b)
 for(let i=0;i<60*65;i++){
   w.step(1/60)
   cuadro(w,fig,r)
   if(!w.follow)break
 }
 r.fin=via.near(d.p).m
 assert(Math.abs(r.fin-b)<.4)
 return cerrar(r)
}
const ini=performance.now()
const controles=estados.map(control),marchas=process.argv.includes('--breve')?[]:[marcha(1),marcha(-1)]
const datos={criterio:'Three.js con las figuras de Stage y los GLB importados. Contactos de bota y casco medidos sobre sueloVisual. Los rayos de lente prueban exclusivamente oclusiones añadidas por los dos nuevos lotes. La proximidad al carro se mide en planta, en vértices visibles y en los cuatro postes con su inclinación de escena. El recorrido sigue el eje real del juego con la mula a 60 Hz. Sin WebGL ni medida de GPU.',plano:M.spawn().plano,
  mallas:Object.fromEntries(Object.entries(lotes).map(([k,v])=>[k,{sha256:v.sha,triangulos:v.n}])),
  huellas:Object.fromEntries(['motor.js','geo.js','figuras.js','pisadas.js','porte.js','lugares.json'].map(k=>[k,sum(web(k))])),controles,marchas}
const casos=[...controles,...marchas]
if(!inicio){
 const b=JSON.parse(read(process.env.ANTES_NUDOS||rel('Nudos9.json')))
 datos.antes=Object.fromEntries([...b.controles,...b.marchas].map(x=>[x.nombre,{cuadros:x.cuadros,huella:x.huella,coincide:casos.find(k=>k.nombre===x.nombre)?.huella===x.huella}]))
}
if(process.argv[2]&&!process.argv[2].startsWith('-'))write(process.argv[2],JSON.stringify(datos,(k,v)=>typeof v==='number'?+v.toFixed(7):v,1)+'\n')
console.log('segundos de la prueba',+((performance.now()-ini)/1000).toFixed(2))
for(const v of casos)console.log(v.nombre,v.cuadros,+v.carro.margen_XY_m.toFixed(4),v.apoyos.elvira.maximo_desfase_m,v.apoyos.mula?.maximo_desfase_m,Object.values(v.visuales).reduce((a,b)=>a+b.ocultos_en_cuadro,0),datos.antes?.[v.nombre]?.coincide)
for(const v of casos){
 assert(!v.ajuste&&v.carro.margen_XY_m>0&&v.carro.postes.every(x=>x.margen_XY_m>0))
 for(const d of Object.values(v.apoyos))assert(d.contactos>0&&d.menor_separacion_peana_XY_m>0&&d.maximo_desfase_m<.015)
 for(const d of Object.values(v.visuales))assert.equal(d.ocultos_en_cuadro,0)
}
