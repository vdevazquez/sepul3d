import {parches,dentroDelParche,triangulosParche} from './parches.js'
import {recorte,caras,dentroDelTramo} from './niveles.js'
import * as T from 'three'
import {alturasVilla,lado,paso,radio} from './region.js'
// Cada tesela mantiene todos sus vértices perimetrales, también a distancia.
// El contacto y la cota consultan siempre la superficie de 1,25 m.
export function paisajeExterior(scene,tex){
 const malla=new T.MeshStandardMaterial({map:tex,color:0x918b7a,vertexColors:true,roughness:.93})
 const cache=new Map(),lotes=[]
 function encajar(){
   const geo=new T.BufferGeometry(),p=[],uv=[],col=[]
   for(const t of [...caras,...triangulosParche])for(const [x,y,z] of t){
     p.push(x,z,-y);uv.push(x/1.82,y/1.82);col.push(.9,.9,.9)
   }
   geo.setAttribute('position',new T.Float32BufferAttribute(p,3))
   geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
   geo.setAttribute('color',new T.Float32BufferAttribute(col,3))
   geo.computeVertexNormals()
   const obj=new T.Mesh(geo,malla)
   obj.receiveShadow=true;obj.userData.exterior=true;obj.name='Niveles_San_Bartolomé'
   scene.add(obj)
 }
 encajar()
 function indices(w,h,d,x0,y0,especial=false){
   const clave=w+' '+h+' '+d+(especial?' '+x0+' '+y0:'')
   if(cache.has(clave))return cache.get(clave)
   const arr=[],k=(x,y)=>(w+1)*y+x
   for(let j=0;j<h;j+=d)for(let i=0;i<w;i+=d){
     if(especial){
       const x=(x0+i+.5)*paso-radio,y=radio-(y0+j+.5)*paso
       if(dentroDelTramo(x,y)||parches.some(o=>dentroDelParche(o,x,y)))continue
     }
     const u=Math.min(i+d,w),v=Math.min(j+d,h)
     if(d===1||i>0&&j>0&&u<w&&v<h){
      arr.push(k(i,j),k(i,v),k(u,j),k(i,v),k(u,v),k(u,j));continue
     }
     const mid=k((i+u)>>1,(j+v)>>1)
     const borde=[]
     for(let b=j;b<v;b+=(i===0?1:v-j))borde.push(k(i,b))
     for(let a=i;a<u;a+=(v===h?1:u-i))borde.push(k(a,v))
     for(let b=v;b>j;b-=(u===w?1:v-j))borde.push(k(u,b))
     for(let a=u;a>i;a-=(j===0?1:u-i))borde.push(k(a,j))
     for(let b=0;b<borde.length;b++)arr.push(mid,borde[b],borde[(b+1)%borde.length])
   }
   const buf=new T.Uint16BufferAttribute(arr,1)
   cache.set(clave,buf)
   return buf
 }
 const z=(x,y)=>.01*alturasVilla[y*lado+x]
 function tile(x0,y0,w,h){
  const n=(w+1)*(h+1),p=new Float32Array(3*n),no=new Int16Array(3*n),uv=new Float32Array(n*2),rgb=new Uint8Array(3*n)
  const g=new T.BufferGeometry()
  let k=0
  for(let j=y0;j<=y0+h;j++)for(let i=x0;i<=x0+w;i++,k++){
   const x=i*paso-radio,y=radio-j*paso,a=z(i,j)
   // El hueco de la malla central está vacío. El cálculo de normales
   // en su perímetro usa una diferencia unilateral desde el exterior.
   const vertical=j>476&&j<720,horizontal=i>476&&i<720
   const b=i===720&&vertical?i:Math.max(0,i-1),c=i===476&&vertical?i:Math.min(i+1,lado-1)
   const d=j===720&&horizontal?j:Math.max(0,j-1),e=j===476&&horizontal?j:Math.min(j+1,lado-1)
   const nx=(z(b,j)-z(c,j))/(paso*(c-b)),nz=(z(i,d)-z(i,e))/(paso*(e-d))
   const f=32767/Math.sqrt(1+nx*nx+nz*nz)
   p[k*3]=x;p[k*3+1]=a;p[k*3+2]=-y
   no[k*3]=Math.round(nx*f);no[k*3+1]=Math.round(f);no[k*3+2]=Math.round(nz*f)
   uv[2*k]=x/1.82;uv[2*k+1]=y/1.82
   const l=230+Math.round(11*Math.sin(x*1.72+Math.cos(y*.68))+6*Math.cos(y*2.7+x))
   rgb[k*3]=rgb[k*3+1]=rgb[k*3+2]=l
  }
  g.setAttribute('position',new T.BufferAttribute(p,3))
  g.setAttribute('normal',new T.BufferAttribute(no,3,true))
  g.setAttribute('color',new T.BufferAttribute(rgb,3,true))
  g.setAttribute('uv',new T.BufferAttribute(uv,2))
  const especial=[recorte,...parches].some(p=>x0*paso-radio<p.x1&&(x0+w)*paso-radio>p.x0&&radio-y0*paso>p.y0&&radio-(y0+h)*paso<p.y1)
  const niveles=[1,2,4,8].map(d=>indices(w,h,especial?1:d,x0,y0,especial))
  g.setIndex(niveles[0]);g.computeBoundingBox();g.computeBoundingSphere()
  const obj=new T.Mesh(g,malla)
  obj.name='Terreno_'+x0+'_'+y0;obj.userData.exterior=true
  obj.receiveShadow=true;scene.add(obj)
  lotes.push([g,g.boundingBox,niveles])
 }
 const cortes=[0,476,720,1196]
 for(let j=0;j<3;j++)for(let i=0;i<3;i++){
  if(j===1&&i===1)continue
  for(let b=cortes[j];b<cortes[j+1];b+=68)for(let a=cortes[i];a<cortes[i+1];a+=68)
   tile(a,b,Math.min(68,cortes[i+1]-a),Math.min(68,cortes[j+1]-b))
 }
 const full=new URLSearchParams(location.search).has('terrenoCompleto')
 return (pos,movil=false,vertical=0)=>{
  for(const [g,c,n] of lotes){
    const d=vertical||c.distanceToPoint(pos)
    const nivel=full?0:movil?(d>550?3:d>175?2:d>95?1:0):(d>1350?3:d>680?2:d>350?1:0)
    if(g.index!==n[nivel])g.setIndex(n[nivel])
  }
 }
}
