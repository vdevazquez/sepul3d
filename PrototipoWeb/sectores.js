// Consumo del glTF histórico en la visita. Se conservan las caras y los
// índices de la exportación. Los UV se orientan por faldón, en metros.
import * as T from 'three'
import tabla from '../Arte/Villa/Casco/Tonos.json' with {type:'json'}
import {uvTeja} from './region.js'
const paleta=[0xd6cabb,0xe1d6c6,0xcac1b6,0xded1bb,0xd8cebc].map(v=>new T.Color(v))
export function orientar(m){
 const ids=m.userData.candidatas
 if(!ids?.length)throw Error('Sector sin inventario')
 const g=m.geometry,{position:p,color:c,normal:n}=g.attributes
 const can=new Float32Array(p.count*3),uv=new Float32Array(p.count*2)
 const usados=new Int32Array(p.count).fill(-1)
 let j=0,dobles=0,teja=0,techos=0,planos=0
 for(const id of ids){
   const [largo,num,rgb,pendientes,grupo]=tabla[id]
   const planosUV=pendientes.map(([x,y,z])=>[x/1e5,y/1e5,z/1000])
   const k=atob(grupo),fondo=paleta[(id*31)%5]
   const [r,v,b]=rgb.map(t=>.91*Math.min(.73,Math.max(.085,(t/255)**2.2)))
   if(k.length!==num||j+3*largo>g.index.count)throw Error('Número de caras no válido '+id)
   techos+=num;planos+=pendientes.length
   for(let a=0;a<largo;a++){
     const paño=a<num?k.charCodeAt(a):0
     const plano=planosUV[paño-1]
     if(paño&&!plano)throw Error('Orientación sin registrar')
     if(paño)teja++
     for(let l=0;l<3;l++){
       const i=g.index.getX(j++)
       if((n.getY(i)>.0001)!==(a<num))throw Error('Orden de caras en '+id)
       const x=p.getX(i),y=-p.getZ(i),z=p.getY(i)
       if(a<num){
          c.setXYZ(i,r,v,b)
          const codigo=id*256+paño
          if(usados[i]!==-1&&usados[i]!==codigo)dobles++
          usados[i]=codigo
          uv[2*i]=x/2;uv[2*i+1]=y/2
          can.set(uvTeja([x,y],plano),i*3)
       }else{
          const f=n.getY(i)<-.01?.73:1
          c.setXYZ(i,fondo.r*f,fondo.g*f,fondo.b*f)
          uv[2*i]=(Math.abs(n.getX(i))>Math.abs(n.getZ(i))?y:x)/2;uv[2*i+1]=z/2
       }
     }
   }
 }
 if(dobles)throw Error('Se necesita duplicar el vértice en la línea de encuentro')
 if(j!==g.index.count)throw Error('Sector más largo que su tabla')
 g.setAttribute('uv',new T.BufferAttribute(uv,2))
 g.setAttribute('tejaUV',new T.BufferAttribute(can,3))
 c.needsUpdate=true
 m.userData.masa=true
 return m.userData.orientacion={piezas:ids.length,cubiertas:techos,planos,teja,dobles}
}
