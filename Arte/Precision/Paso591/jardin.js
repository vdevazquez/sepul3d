// Solo material. El soporte lo recorta tramado.js con la misma malla de suelo del juego.
// La hojarasca bajo copas es una hipótesis visual y deliberadamente no entra en sobreAdoquin.
import banda from './J01.json' with {type:'json'}
export function sueloJardin(T,superficie,ao=null){
 const original=superficie(banda),g=original.toNonIndexed(),n=256
 // La proyección horizontal se estiraba verticalmente hasta seis veces en el escarpe.
 // Reproyectar los triángulos abruptos sobre su plano dominante, sin mover vértices.
 g.userData={...original.userData,verticales:0}
 const p=g.attributes.position,v=g.attributes.uv
 const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
 for(let i=0;i<p.count;i+=3){
  a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1);c.fromBufferAttribute(p,i+2)
  b.sub(a).cross(c.sub(a)).normalize()
  if(Math.abs(b.y)>=Math.max(Math.abs(b.x),Math.abs(b.z)))continue
  g.userData.verticales++
  for(let k=i;k<i+3;k++)v.setXY(k,(Math.abs(b.x)>Math.abs(b.z)?p.getZ(k):p.getX(k))/1.86,p.getY(k)/1.86)
 }
 original.dispose()
 const rgb=new Uint8ClampedArray(n*n*4),h=new Uint8ClampedArray(rgb.length)
 let seed=49359
 const random=()=>(seed=seed*16807%2147483647)/2147483647
 const tab=[3,8,18,63,128].map(w=>[w,Float32Array.from({length:w*w},()=>random()-.5)])
 function ruido(x,y,j){
  const [w,t]=tab[j],a=Math.floor(x*w),b=Math.floor(y*w)
  const aa=(a+1)%w,bb=(b+1)%w
  let u=x*w-a,v=y*w-b
  u=u*u*(3-2*u);v=v*v*(3-2*v)
  return (1-v)*(t[b*w+a]*(1-u)+t[b*w+aa]*u)+v*(t[bb*w+a]*(1-u)+t[bb*w+aa]*u)
 }
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=4*(y*n+x),u=x/n,v=y/n
  const bosque=ruido(u,v,0)*.5+ruido(u,v,1)*.75+ruido(u,v,2)*.48
  const grano=ruido(u,v,3)*1.1+ruido(u,v,4)*.6+(random()-.5)*.9
  const b=63*grano+24*bosque
  rgb[i]=109+b+24*bosque;rgb[i+1]=103+b-14*bosque;rgb[i+2]=69+.86*b-8*bosque;rgb[i+3]=255
  h[i]=h[i+1]=h[i+2]=115+120*grano;h[i+3]=255
 }
 // Variación milimétrica. No se añaden troncos ni se proponen especies.
 for(let i=0;i<520;i++){
  const u=random()*n,v=random()*n,a=random()*Math.PI,l=1+random()*5,f=random()-.12
  for(let t=-l;t<l;t+=.61){
   const k=4*((Math.round(v+Math.sin(a)*t)&255)*n+(Math.round(u+Math.cos(a)*t)&255))
   rgb[k]+=72*f;rgb[k+1]+=47*f;rgb[k+2]+=18*f
   h[k]=h[k+1]=h[k+2]=212
  }
 }
 function tex(data,color){
  const m=new T.DataTexture(new Uint8Array(data.buffer),n,n)
  m.generateMipmaps=true;m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4
  m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter
  if(color)m.colorSpace=T.SRGBColorSpace
  m.needsUpdate=true
  return m
 }
 const map=tex(rgb,true),bumpMap=tex(h,false),pos=g.attributes.position
 const tint=[]
 for(let i=0;i<pos.count;i++){
  const x=pos.getX(i),y=-pos.getZ(i)
  const f=.18*Math.sin(x*1.173+y*.29)+.08*Math.sin(y*2.67-x*.28)
  tint.push(.95+.9*f,.98+.54*f,.88+.52*f)
 }
 g.setAttribute('color',new T.Float32BufferAttribute(tint,3))
 const mat=new T.MeshStandardMaterial({map,aoMap:ao,bumpMap,bumpScale:.017,roughness:.96,metalness:0,vertexColors:true,
  polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2})
 const suelo=new T.Mesh(g,mat)
 suelo.name='Cobertura_J01';suelo.userData.fija='firme';suelo.receiveShadow=true
 return suelo
}
