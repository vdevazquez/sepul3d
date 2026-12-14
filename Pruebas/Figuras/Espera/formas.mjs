// Cotejo de los apoyos de la fila en su ubicación real. El ensayo no añade
// obstáculos a la calzada y usa las raíces procedentes del estado de misión.
import {partida,personaFila,persona,formar,T,sueloVisual,dist,estado,tmp,f as archivoWeb}from'./fuente.mjs'
import fs from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const etiqueta=process.env.ENSAYO||'Actual'
const v=()=>new T.Vector3(),a=v(),b=v(),c=v(),u=v(),r=v(),z=v()
const q=new T.Quaternion()
const tr=new T.Triangle()
const entrada=path=>fs.readFileSync(archivoWeb(path))
const hash=datos=>createHash('sha256').update(datos).digest('hex')
const firma=path=>hash(entrada(path))
const escribir=(f,dato)=>fs.writeFileSync(tmp(f),JSON.stringify(dato,(k,z)=>typeof z==='number'?+z.toFixed(9):z,2)+'\n')
const rad=180/Math.PI
const maximo=(r,n,t,x,modo=1)=>{
 if(!(n in r)||x*modo>r[n].x*modo)r[n]={t,x}
}
const malla=(o,prueba)=>{
 const conteos={objetos:0,vertices:0,caras:0}
 o.traverse(h=>{
  if(!h.isMesh)return
  const i=h.geometry.index.array,{normal:n,position:p,color:c}=h.geometry.attributes
  conteos.objetos++;conteos.vertices+=p.count;conteos.caras+=i.length/3
  if(prueba){
   assert(i.every(k=>k>=0&&k<p.count)&&i.length%3===0)
   for(const m of [n,p,c])assert(m.count===p.count&&m.array.every(Number.isFinite))
  }
 })
 return conteos
}
function postura(o){
 const v=[]
 o.traverse(h=>v.push(...h.matrixWorld.elements))
 return new Float64Array(v)
}
function soporte(pie){
 const p=pie.geometry.attributes.position
 let fondo=1,techo=-1
 const mirar=x=>{
  const delta=x.y-sueloVisual([x.x,-x.z])
  fondo=Math.min(fondo,delta);techo=Math.max(techo,delta)
 }
 for(let i=0;i<12;i++){
  a.fromBufferAttribute(p,i).applyMatrix4(pie.matrixWorld)
  b.fromBufferAttribute(p,(i+1)%12).applyMatrix4(pie.matrixWorld)
  for(let j=0;j<12;j++){
   c.lerpVectors(a,b,j/12)
   for(let k=0;k<=5;k++)mirar(u.copy(c).lerp(r.setFromMatrixPosition(pie.matrixWorld),k/5))
  }
 }
 return {fondo,techo}
}
// Distancia entre los ejes de los dos antebrazos y las manos. 
function brazos(m,n){
 const codo=o=>v().setFromMatrixPosition(o.matrixWorld)
 const palma=o=>v().set(0,-.287,-.008).applyMatrix4(o.matrixWorld)
 const a=codo(m),b=palma(m),p=codo(n),q=palma(n)
 const f=v().subVectors(b,a),g=v().subVectors(q,p),h=v().subVectors(a,p)
 const ff=f.lengthSq(),fg=f.dot(g),gg=g.lengthSq(),fh=f.dot(h),gh=g.dot(h)
 const det=ff*gg-fg**2,limite=x=>Math.min(1,Math.max(0,x))
 let u=det>1e-12?limite((fg*gh-gg*fh)/det):0
 const t=limite((fg*u+gh)/gg)
 u=limite((fg*t-fh)/ff)
 return {eje:r.lerpVectors(a,b,u).distanceTo(z.lerpVectors(p,q,t)),palmas:b.distanceTo(q),codos:a.distanceTo(p)}
}
// El volumen de la palma del modelo se transforma en esfera unitaria.
// Un valor <= 1 confirma que la superficie del objeto entra en ese volumen.
function toca(o,mano){
 const matriz=mano.matrixWorld.clone().invert().multiply(o.matrixWorld)
 const p=o.geometry.attributes.position,idx=o.geometry.index.array
 const unidad=v().set(1/.035,1/.063,1/.048)
 const puntos=Array.from({length:p.count},(_,k)=>v().fromBufferAttribute(p,k).applyMatrix4(matriz).add(c.set(0,.287,.008)).multiply(unidad))
 let d=Infinity
 for(let j=0;j<idx.length;j+=3){
  tr.set(puntos[idx[j]],puntos[idx[j+1]],puntos[idx[j+2]])
  tr.closestPointToPoint(a.set(0,0,0),u)
  d=Math.min(d,u.length())
 }
 return d
}
function tejidos(t,partes){
 const q=t.geometry.index.array,{position:p,hilo:h}=t.geometry.attributes
 const triangulos=[]
 const manto=k=>Math.floor(h.getW(k))%32===3
 for(let j=0;j<q.length;j+=3){
  const [i,k,l]=q.subarray(j,j+3)
  if(!(manto(i)&&manto(k)&&manto(l)))continue
  const y0=Math.min(p.getY(i),p.getY(k),p.getY(l)),y1=Math.max(p.getY(i),p.getY(k),p.getY(l))
  if(y1-y0<.000001||y0>.415)continue
  const xyz=[i,k,l].map(z=>v().fromBufferAttribute(p,z))
  triangulos.push({xyz,caja:new T.Box3().setFromPoints(xyz)})
 }
 const ray=new T.Ray(),limite=new T.Box3(),entre=new T.Matrix4()
 const dir=v(),hit=v(),seg=new T.Box3()
 function lado(a,b,m){
  const l=dir.subVectors(b,a).length()
  ray.set(a,dir.normalize())
  seg.makeEmpty().expandByPoint(a).expandByPoint(b)
  if(!seg.intersectsBox(m.caja))return false
  return !!ray.intersectTriangle(...m.xyz,false,hit)&&hit.distanceTo(a)<l
 }
 return ()=>{
  const inv=t.matrixWorld.clone().invert()
  const golpes=[0,0,0,0]
  for(const [index,o]of partes.entries()){
   entre.multiplyMatrices(inv,o.matrixWorld)
   const idx=o.geometry.index.array,p=o.geometry.attributes.position
   const pts=Array.from({length:p.count},(_,k)=>v().fromBufferAttribute(p,k).applyMatrix4(entre))
   limite.setFromPoints(pts)
   const cand=triangulos.filter(m=>limite.intersectsBox(m.caja))
   if(!cand.length)continue
   for(let j=0;j<idx.length;j+=3){
    const a=pts[idx[j]],b=pts[idx[j+1]],c=pts[idx[j+2]]
    limite.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c)
    for(const m of cand)if(m.caja.intersectsBox(limite)&&(lado(a,b,m)||lado(b,c,m)||lado(c,a,m))){
     golpes[index]++
     break
    }
   }
  }
  return golpes
 }
}
function control(o,animar,w,i){
 const id='fila'+i
 const p=w.pos[id]
 const t=o.getObjectByName('Jubón, manto y cinto'),h=o.getObjectByName('Cabeza y tocado')
 const piezas=o.getObjectsByProperty('name','Antebrazo y mano')
 const mangas=o.getObjectsByProperty('name','Manga')
 const objeto=t.children.find(x=>x.name.startsWith('Puesto · '))
 const mano=({0:[0],1:[0,1],2:[0,1],5:[1]})[i]||[]
 animar()
 const vuelto=tejidos(t,[...mangas,...piezas])
 const inicio=postura(o)
 const salida={i,p,desvio:-o.rotation.y*rad,antes:malla(persona(i%2?'vecina':'vecino'),false),
  actual:malla(o,true),huella:hash(Buffer.from(inicio.buffer)),articulo:objeto?.name||null,
  talla:new T.Box3().setFromObject(o,true).getSize(v()).y,apoyos:o.userData.apoyos.map(soporte),
  maximos:{},inicio:w.data.t}
 const muestras=salida.maximos,mirada=v(),poses=[]
 let rango
 const centro=v().setFromMatrixPosition(o.matrixWorld)
 const pies=o.userData.apoyos.map(p=>p.matrixWorld.clone())
 const n=Number(process.env.TICS||1080)
 const anchos=[]
 for(let paso=0;paso<=n;paso++){
  const s=paso/60,tm=w.data.t+s
  animar(tm)
  for(const [j,pie]of o.userData.apoyos.entries()){
   const e=pie.matrixWorld.elements,r=pies[j].elements
   maximo(muestras,'derivaSuela',s,Math.max(...e.map((x,i)=>Math.abs(x-r[i]))))
  }
  if(paso%60===0){
   const antes=postura(o);animar(tm)
   const despues=postura(o)
   maximo(muestras,'pausa',s,Math.max(...antes.map((x,i)=>Math.abs(x-despues[i]))))
  }
  if(paso%15===0){
   if(objeto)for(const j of mano)maximo(muestras,'contactoPalma'+j,s,toca(objeto,piezas[j]))
   const q=vuelto()
   for(let j=0;j<4;j++)maximo(muestras,'roce'+j,s,q[j])
   const post=new T.Box3().setFromObject(o,true)
   anchos.push({s,post})
  }
  const manoAB=brazos(...piezas)
  for(const k of ['palmas','eje','codos'])maximo(muestras,k,s,manoAB[k],-1)
  h.getWorldQuaternion(q);u.set(0,0,-1).applyQuaternion(q)
  if(paso)maximo(muestras,'velocidadMirada',s,u.angleTo(mirada)*60*rad)
  mirada.copy(u)
  if(paso%30===0)poses.push([s,Math.atan2(u.x,-u.z)*rad])
 }
 salida.poses=poses
 return {salida,anchos}
}
const w=partida()
const objetos=Array.from({length:w.state.cola},(_,i)=>personaFila(i))
const ensayos=objetos.map((o,i)=>control(o,formar(o,i,w),w,i))
const cotas=[]
for(let i=0;i<6;i++){
 let d=Infinity
 for(const [j,{s,post:a}]of ensayos[i].anchos.entries()){
  const b=ensayos[i+1].anchos[j].post
  const x=Math.max(a.min.x-b.max.x,b.min.x-a.max.x,0)
  const z=Math.max(a.min.z-b.max.z,b.min.z-a.max.z,0)
  d=Math.min(d,Math.hypot(x,z))
 }
 cotas.push(d)
}
const personas=ensayos.map(r=>r.salida)
const resumen={figuras:firma('figuras.js'),escena:firma('escena.js'),T:T.REVISION,apoyos:14,holgura_cajas:cotas,personas}
for(const e of personas){
 const m=e.maximos
 console.log(e.i,+(e.talla).toFixed(3),e.actual.caras,
  ...Object.values(m).filter((x,k)=>Object.keys(m)[k].startsWith('contacto')).map(q=>+q.x.toFixed(2)),
  'roces',...[0,1,2,3].map(j=>m['roce'+j].x),
  'eje',+m.eje.x.toFixed(3),'pies',+m.derivaSuela.x.toFixed(7),
  'pausa',+m.pausa.x.toFixed(9),'velocidad',+m.velocidadMirada.x.toFixed(3))
}
console.log('holgura',cotas.map(x=>+x.toFixed(3)))
escribir('Control'+etiqueta+'.json',resumen)
