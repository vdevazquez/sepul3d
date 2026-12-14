/**
 * Compara los vértices animados de Elvira con las secciones de los
 * triángulos del tronco rígido de Castaña y del asiento en su propio marco.
 * La magnitud es separación en un eje, no distancia euclídea al triángulo.
 */
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {V} from '../../Arte/Montura/taller.mjs'
import {crearCaballo} from '../../Arte/Montura/caballo.mjs'
import {crearArriera,montar,HITO} from '../../Arte/Montura/arriera.mjs'
import {llano,marco} from '../../Arte/Montura/apoyo.mjs'
import {Marcha} from '../../Arte/Montura/marcha.mjs'
const c=crearCaballo(),a=crearArriera(),r=marco(0,0,0,llano),m=new Marcha(c,r,llano)
const g=c.objeto.geometry
const grupos=g.userData.lotes
function caras(lotes,vertical){
 const celdas=new Map()
 const f=v=>Math.floor(13*v)
 const proyectar=p=>vertical?V(p.x,p.z,p.y):V(p.y,p.z,p.x)
 for(const i of lotes){
  const A=grupos[i][2],B=grupos[i+1]?.[2]||g.index.count/3
  for(let k=A;k<B;k++){
   let [a,b,c]=[0,1,2].map(j=>proyectar(V().fromBufferAttribute(g.attributes.position,g.index.getX(k*3+j))))
   const u=b.clone().sub(a),v=c.clone().sub(a),D=u.x*v.y-u.y*v.x
   if(Math.abs(D)<1e-10)continue
   for(let x=f(Math.min(a.x,b.x,c.x));x<=f(Math.max(a.x,b.x,c.x));x++)for(let y=f(Math.min(a.y,b.y,c.y));y<=f(Math.max(a.y,b.y,c.y));y++){
    const key=x*1000+y
    if(!celdas.has(key))celdas.set(key,[])
    celdas.get(key).push({a,u,v,D})
   }
  }
 }
 return p=>{
  const q=proyectar(p),celda=celdas.get(f(q.x)*1000+f(q.y))
  if(!celda)return Infinity
  let alto=-Infinity,bajo=Infinity
  for(const {a,u,v,D} of celda){
   const x=q.x-a.x,y=q.y-a.y
   const r=(x*v.y-y*v.x)/D,s=(u.x*y-u.y*x)/D
   if(r<0||s<0||r+s>1)continue
   const h=a.z+u.z*r+v.z*s
   alto=Math.max(alto,h);bajo=Math.min(bajo,h)
  }
  return vertical?q.z-alto:Math.max(q.z-alto,bajo-q.z)
 }
}
const tronco=grupos.flatMap(([n],i)=>n.startsWith('Pecho ·')?[i]:[])
const asiento=grupos.flatMap(([n],i)=>n.startsWith('Asiento ·')||n==='Gualdrapa y asiento'?[i]:[])
assert(tronco.length===1&&asiento.length===3)
const cuerpo=caras(tronco,false),silla=caras(asiento,true)
const resultado={unidad:'metro, segundo',cuadros:252,vertices:0,triangulos_tronco:tronco,triangulos_silla:asiento,
  tronco:{},cruce:{},sentada:{},asiento:{}}
const p=V()
for(let k=0;k<252;k++){
 const t=k/60;m.actualizar(r,1/60,0,0)
 const s=montar(a,c,m,r,llano,t)
 a.objeto.updateMatrixWorld(true)
 const g=a.objeto.geometry,list=g.userData.lotes,inv=c.cuerpo.q.clone().invert()
 for(let n=0;n<list.length;n++){
  const [id,ini]=list[n],fin=list[n+1]?.[1]||g.attributes.position.count
  function guardar(tabla,d,v){
   if(!Number.isFinite(d))return
   if(!tabla[id]||tabla[id].separacion>d)tabla[id]={separacion:d,t,vertice:v,posicion:p.toArray(),muestras:tabla[id]?.muestras??0}
   tabla[id].muestras++
  }
  for(let i=ini;i<fin;i++){
   a.objeto.getVertexPosition(i,p);p.sub(c.cuerpo.p).applyQuaternion(inv).add(c.cuerpo.o)
   resultado.vertices++
   const z=cuerpo(p)
   guardar(resultado.tronco,z,i)
   if(s.clave>=2.35&&s.clave<=2.787&&['Rodilla_D','Zapato_D','Saya de camino · vuelo derecho'].includes(id)&&Math.abs(p.x)<.22)
    guardar(resultado.cruce,silla(p),i)
   if(s.clave>=HITO.silla){
    guardar(resultado.sentada,z,i)
    if(id==='Saya de camino · asiento y talle')guardar(resultado.asiento,silla(p),i)
   }
  }
 }
}
fs.writeFileSync(new URL('Volumen.json',import.meta.url),JSON.stringify(resultado,(_,v)=>typeof v==='number'?Math.round(v*1e8)/1e8:v,2)+'\n')
for(const id of ['tronco','cruce','sentada','asiento']){
 const grupos=Object.entries(resultado[id])
 const m=grupos.sort(([,a],[,b])=>a.separacion-b.separacion)[0]
 if(!m)throw Error('Sin muestras en '+id)
 console.log(id,m[0],m[1].separacion,m[1].muestras)
 if(id!=='asiento')assert(m[1].separacion>=0)
 else assert(Math.abs(m[1].separacion)<.0001)
}
