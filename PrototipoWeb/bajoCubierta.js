import * as T from 'three'
import cruce from '../Arte/Nube/bajo0566.json' with {type:'json'}
import remate from '../Arte/Nube/bajo0585.json' with {type:'json'}
const partes=[cruce,remate]
const retirar=new Map(partes.flatMap(p=>[...p.indices,...p.cortes.map(c=>c.indice)].map(t=>[t,p.parte])))
export function asignar(indices,respaldo,i,j,a,b){
 const t=2*(610*i+j)
 const guardar=(cara,u,v,w)=>{
  const id=retirar.get(cara)
  if(id)(respaldo[id]??=[]).push(u,v,w)
  else indices.push(u,v,w)
 }
 guardar(t,a,b,a+1)
 guardar(t+1,b,b+1,a+1)
}
export function cubrir(scene,geo,respaldo,material,surfaces){
 const activar=partes.map(bajo=>[bajo.parte,recorte(scene,geo,respaldo[bajo.parte],material,surfaces,bajo)])
 // Conservar la superficie completa hasta la carga efectiva de su cubierta.
 return modelos=>{for(const [id,cambiar] of activar)cambiar(!!modelos?.[id]?.visible)}
}
// En los bordes se conservan las normales, UV, tintes y alturas del triángulo
// original. Solo se corta por el polígono privado de la cubierta.
function recorte(scene,geo,base,material,surfaces,bajo){
 const baseGeo=new T.BufferGeometry(),ajustada=new T.BufferGeometry(),datos={}
 for(const [k,v] of Object.entries(geo.attributes)){
  baseGeo.setAttribute(k,v)
  datos[k]=[]
 }
 baseGeo.setIndex(base)
 const box=baseGeo.boundingBox=new T.Box3(),v=new T.Vector3()
 for(const n of base)box.expandByPoint(v.fromBufferAttribute(geo.attributes.position,n))
 baseGeo.boundingSphere=box.getBoundingSphere(new T.Sphere())
 for(const {indice,triangulos} of bajo.cortes){
  const cell=indice>>1,i=Math.floor(cell/610),j=cell%610,a=i*611+j,b=a+611
  const indices=indice%2?[b,b+1,a+1]:[a,b,a+1]
  for(const tri of triangulos)for(const [x,y,z] of tri){
   const u=2*(x+152.5)-j,t=2*(152.5-y)-i
   const weights=indice%2?[1-u,u+t-1,1-t]:[1-u-t,t,u]
   datos.position.push(x,z,-y)
   for(const [k,attr] of Object.entries(geo.attributes)){
    if(k==='position')continue
    for(let n=0;n<attr.itemSize;n++){
     let value=0
     for(let q=0;q<3;q++)value+=weights[q]*attr.getComponent(indices[q],n)
     datos[k].push(value)
    }
   }
  }
 }
 for(const [k,values] of Object.entries(datos))ajustada.setAttribute(k,new T.Float32BufferAttribute(values,geo.attributes[k].itemSize))
 const par=[baseGeo,ajustada].map((geometry,i)=>{
  const m=new T.Mesh(geometry,material)
  m.receiveShadow=true;m.userData.fija='suelo';m.name=bajo.parte+'_'+(i?'Recorte':'Referencia')
  scene.add(m);surfaces.push([m,material])
  return m
 })
 return lab=>{par[0].visible=!lab;par[1].visible=lab}
}
