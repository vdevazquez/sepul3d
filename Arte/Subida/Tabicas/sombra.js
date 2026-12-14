// La sombra de contacto utiliza exclusivamente triángulos de la cara superior.
// La proyección se calcula en coordenadas locales del personaje. En el resto de
// la villa se conserva el retículo ordinario de sombraContacto.
export function contactosTabicas(T,celdas,caras,vertices,altura,activa=true){
 const sectores=new Map(),porObjeto=new WeakMap()
 if(!activa||!celdas.size)return ()=>false
 const iz=-59,de=-43,ab=27,ar=42
 const direccion=(x,y)=>1000*Math.floor((152.5-y)*2)+Math.floor((152.5+x)*2)
 function guardar(a,b,c){
  const x=Math.min(a[0],b[0],c[0]),y=Math.min(a[1],b[1],c[1])
  const u=Math.max(a[0],b[0],c[0]),v=Math.max(a[1],b[1],c[1])
  if(x>de||u<iz||y>ar||v<ab)return
  const mat={a,b,c,x,y,u,v,numero:0}
  const desde=direccion(x,v),hasta=direccion(u,y)
  for(let f=Math.floor(desde/1000);f<=Math.floor(hasta/1000);f++)
   for(let j=desde%1000;j<=hasta%1000;j++){
    const id=f*1000+j
    if(!sectores.has(id))sectores.set(id,[])
    sectores.get(id).push(mat)
   }
 }
 for(const [a,b,c,t]of caras)if(t===0)guardar(vertices[a],vertices[b],vertices[c])
 const v=(x,y)=>[x,y,Math.fround(altura([x,y]))]
 for(let x=iz;x<de;x+=.5)for(let y=ar;y>ab;y-=.5){
  if(celdas.has(direccion(x,y)))continue
  const a=v(x,y),b=v(x,y-.5),c=v(x+.5,y),d=v(x+.5,y-.5)
  guardar(a,b,c);guardar(b,d,c)
 }
 let marca=0
 function nuevo(sh,radio){
  let total=0
  // Reserva por longitud de aristas de cada celda. El conjunto local es compartido.
  const geom=new T.BufferGeometry()
  geom.setAttribute('position',new T.BufferAttribute(new Float32Array(9*4096),3).setUsage(T.DynamicDrawUsage))
  geom.boundingSphere=new T.Sphere(new T.Vector3(),radio+1.5)
  const reg={actual:geom,ordinaria:sh.geometry}
  porObjeto.set(sh,reg)
  return reg
 }
 return (sh,actor)=>{
  const x=actor.position.x,y=-actor.position.z,z=actor.position.y
  let reg=porObjeto.get(sh)
  if(x< -57||x> -45||y<30||y>39||actor.userData.apoyos?.length!==2){
   if(reg)sh.geometry=reg.ordinaria
   return false
  }
  const radio=.5*Math.hypot(...sh.material.uniforms.ancho.value.toArray())+.004
  if(!reg)reg=nuevo(sh,radio)
  const co=Math.cos(actor.rotation.y),si=Math.sin(actor.rotation.y),m=++marca
  const a=x-radio,b=x+radio,c=y-radio,d=y+radio
  const desde=direccion(a,d),hasta=direccion(b,c)
  const pos=reg.actual.attributes.position
  const data=pos.array
  let n=0
  function punto(q){
   const u=q[0]-x,v=y-q[1]
   data[n++]=u*co-v*si;data[n++]=q[2]-z;data[n++]=u*si+v*co
  }
  for(let f=Math.floor(desde/1000);f<=Math.floor(hasta/1000);f++)
   for(let j=desde%1000;j<=hasta%1000;j++){
    const piezas=sectores.get(f*1000+j)
    if(!piezas)continue
    for(let i=0;i<piezas.length;i++){
     const p=piezas[i]
     if(p.numero===m||p.x>b||p.u<a||p.y>d||p.v<c)continue
     p.numero=m
     punto(p.a);punto(p.b);punto(p.c)
    }
   }
  if(n>data.length)throw Error('Revisar la cobertura de sombras de la Subida')
  if(!n){sh.geometry=reg.ordinaria;return false}
  sh.geometry=reg.actual
  sh.geometry.setDrawRange(0,n/3)
  pos.clearUpdateRanges();pos.addUpdateRange(0,n);pos.needsUpdate=true
  return true
 }
}
