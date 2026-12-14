import {esMuro,coordenada,materialMuro} from '../Arte/Geometria/Barbacana/Muro/paramento.js'
import {mojado} from './humedad.js'
import * as T from 'three'
import {bordeFaces,bordeVertices,usarNube} from './borde.js'
export function talud(scene,texture,ao,surfaces){
 if(!usarNube)return
 // Uniones de normales independientes para rasante, pie estimado y paño superior.
 for(const type of [0,1,2,3]){
  const pos=[],colors=[],uv=[],uv1=[],uv2=[],ids=new Map(),index=[]
  for(const [a,b,c,material] of bordeFaces){
   if(type!==(esMuro(a,b,c,material)?3:material))continue
   for(const id of [a,b,c]){
    if(!ids.has(id)){
      const [x,y,z]=bordeVertices[id],u=-.495203044*(x-23.75)+.86877727*(y-26.75)
      ids.set(id,pos.length/3);pos.push(x,z,-y)
      if(type===3)uv.push(...coordenada(x,y,z));else if(!type)uv.push(x/1.82,y/1.82);else uv.push(u/1.82,z/1.82)
      uv1.push(x/450+.5,y/450+.5);uv2.push(x/305+.5,y/305+.5)
      const f=type?.66+.26*Math.min(1,Math.max(0,(z-75.8)*.5)):.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
      colors.push(f,f,f)
    }
    index.push(ids.get(id))
   }
  }
  if(!index.length)continue
  const geo=new T.BufferGeometry()
  geo.setIndex(index)
  for(const [k,values,length] of [['position',pos,3],['uv',uv,2],['uv1',uv1,2],['uv2',uv2,2],['color',colors,3]])geo.setAttribute(k,new T.Float32BufferAttribute(values,length))
  geo.computeVertexNormals()
  const mat=type===3?materialMuro(T):new T.MeshStandardMaterial({color:[0x969493,0xaaa18f,0xb0a897][type],roughness:type?.9:.61,metalness:type?0:.054,map:texture,aoMap:type?null:ao,vertexColors:true})
  if(!type)mojado(mat)
  const obj=new T.Mesh(geo,mat)
  obj.name='Barbacana_'+type;obj.userData.fija=type?'pared':'suelo';obj.castShadow=!!type;obj.receiveShadow=true;scene.add(obj)
  if(!type)surfaces.push([obj,mat])
 }
}
