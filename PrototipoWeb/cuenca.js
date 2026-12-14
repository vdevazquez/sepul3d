// Geometría pura del fondo. La misma función sirve a Three.js y al montaje de Blender.
import * as T from 'three'
import {decompress} from 'fzstd'
import {alturaVilla,radio} from './region.js'
import fondo from '../Arte/Villa/Exterior/Fondo.json' with {type:'json'}
export function cuenca(mat){
 const {eje,inicio:a,fin:b}=fondo,n=eje.length
 const raw=decompress(Uint8Array.fromBase64?Uint8Array.fromBase64(fondo.z):Uint8Array.from(atob(fondo.z),c=>c.charCodeAt(0)))
 if(raw.length!==2*n*n)throw Error('Faltan cotas de paisaje')
 const h=new Int16Array(n*n)
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k++)h[k]=(raw[k]|raw[k+h.length]<<8)+(i?h[k-1]:0)
 const grupo=new T.Group()
 grupo.name='Entorno_MDT05'
 // La tira interior sigue los 4.784 segmentos del terreno de 1,25 m.
 for(let v=0;v<n-1;v+=48)for(let u=0;u<n-1;u+=48){
   const pos=[],uv=[],col=[],ids=[],mapa=new Map(),geom=new T.BufferGeometry()
   const punto=(x,y,z)=>{
    const clave=(x+2500)*4*20001+(y+2500)*4
    if(mapa.has(clave))return mapa.get(clave)
    const r=Math.max(Math.abs(x),Math.abs(y))
    if(r===radio)z=alturaVilla(x,y)
    const k=pos.length/3,velo=T.MathUtils.smoothstep(r,800,2350)
    pos.push(x,z,-y);uv.push(x/5000+.5,y/5000+.5)
    col.push(.75+.08*velo,.78+.09*velo,.81+.13*velo)
    mapa.set(clave,k);return k
   }
   for(let j=v;j<Math.min(n-1,v+48);j++)for(let i=u;i<Math.min(n-1,u+48);i++){
     if(i>=a&&i<b&&j>=a&&j<b)continue
     const A=punto(eje[i],-eje[j],h[j*n+i]),B=punto(eje[i],-eje[j+1],h[(j+1)*n+i])
     const C=punto(eje[i+1],-eje[j+1],h[(j+1)*n+i+1]),D=punto(eje[i+1],-eje[j],h[j*n+i+1])
     const fan=(x,y,z)=>{
       const xx=pos[x*3],xy=-pos[x*3+2],yx=pos[y*3],yy=-pos[y*3+2]
       const n=Math.round(Math.max(Math.abs(yx-xx),Math.abs(yy-xy))*.8)
       let p=x
       for(let s=1;s<=n;s++){
         const q=s===n?y:punto(xx+(yx-xx)*s/n,xy+(yy-xy)*s/n,0)
         ids.push(p,q,z);p=q
       }
     }
     if(i===b&&j>=a&&j<b)fan(A,B,D)
     else if(j===b&&i>=a&&i<b)fan(D,A,B)
     else ids.push(A,B,D)
     if(i===a-1&&j>=a&&j<b)fan(C,D,B)
     else if(j===a-1&&i>=a&&i<b)fan(B,C,D)
     else ids.push(B,C,D)
   }
   if(!ids.length)continue
   geom.setAttribute('position',new T.Float32BufferAttribute(pos,3))
   geom.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   geom.setAttribute('color',new T.Float32BufferAttribute(col,3))
   geom.setIndex(ids);geom.computeVertexNormals();geom.computeBoundingSphere()
   grupo.add(new T.Mesh(geom,mat))
 }
 return grupo
}
