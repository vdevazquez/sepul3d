/*
 * Visibilidad conservadora en CPU para el prototipo. No simplifica el terreno, no
 * rellena ventanas ni usa las huellas como sustituto de la malla de una fachada.
 * Solo una cara opaca real puede tapar otro bloque, y debe cubrir cada celda
 * completa. Ante dudas de orientación, recorte o distancia se dibuja el bloque.
 * Las sombras usan otra matriz y otros lados de las caras.
 */
import * as T from 'three'
import {lineasDeVision} from './senales.js'
import {memoriaSolar} from './sombras.js'
const W=200,H=112,franja=.00075
const punto=new T.Vector3(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),ba=new T.Vector3(),ca=new T.Vector3()
function vertex(dst,attr,idx,i,matrix){
 return dst.fromBufferAttribute(attr,idx?idx.getX(i):i).applyMatrix4(matrix)
}
function esquinas({min:L,max:R}){
 const result=[]
 for(const x of [L.x,R.x])for(const y of [L.y,R.y])for(const z of [L.z,R.z])result.push(x,y,z)
 return result
}
function datos(m){
 const geo=m.geometry,{position:p}=geo.attributes,idx=geo.index,nt=(idx||p).count,mat=m.material
 const matrix=m.matrixWorld
 // Las caras de una misma pared suelen compartir una diagonal aunque tengan UV
 // diferentes. La unión solo se usa como obstáculo si su proyección es convexa.
 const caras=[],edges=new Map()
 const ocluye=m.userData.fija==='pared'&&mat.depthWrite&&!mat.alphaTest&&!mat.transparent&&mat.opacity===1
 const whole=new T.Box3()
 function cara(a,b,c,area){
  const k=[a,b,c],dist=[b.distanceToSquared(a),c.distanceToSquared(b),a.distanceToSquared(c)]
  const i=dist.indexOf(Math.max(...dist))
  let p=k[i].toArray(),q=k[(i+1)%3].toArray(),r=k[(i+2)%3].toArray()
  let key=p+'|'+q,other=q+'|'+p
  if(edges.has(other)){
   const n=edges.get(other)
   // Triángulos [a,b,c] y [b,a,d] producen el contorno [a,d,b,c].
   // Verificación de convexidad por separado en cada vista.
   caras[n].pts.splice(3,0,...r)
   caras[n].area+=area
   edges.delete(other)
  }else{
   edges.set(key,caras.length)
   caras.push({pts:[...p,...q,...r],area})
  }
 }
 const exterior=m.userData.fija==='suelo'
 if(exterior&&geo.boundingBox)whole.copy(geo.boundingBox).applyMatrix4(matrix)
 const hojas=[]
 const step=exterior?nt:3*96
 for(let first=0;first<nt;first+=step){
  const end=Math.min(first+step,nt)
  const box=exterior&&!whole.isEmpty()?whole:new T.Box3()
  if(box!==whole){
   for(let i=first;i<end;i+=3){
    vertex(a,p,idx,i,matrix);vertex(b,p,idx,i+1,matrix);vertex(c,p,idx,i+2,matrix)
    box.expandByPoint(a).expandByPoint(b).expandByPoint(c)
    if(ocluye){
     const area=ba.subVectors(b,a).cross(ca.subVectors(c,a)).lengthSq()
     if(area>5)cara(a,b,c,Math.sqrt(area)*.5)
    }
   }
   whole.union(box)
  }
  hojas.push({box,pts:esquinas(box),first,end})
 }
 const side=mat.side,shadowSide=mat.shadowSide??[T.BackSide,T.FrontSide,T.DoubleSide][side]
 for(let face of caras){
   face.box=new T.Box3().setFromArray(face.pts)
   face.box.getCenter(punto)
   face.x=punto.x;face.y=punto.y;face.z=punto.z
 }
 return {malla:m,box:whole,pts:esquinas(whole),caras,side,shadowSide,hojas,cast:m.castShadow,flip:matrix.determinant()<0}
}

class Pantalla{
 constructor(){
  this.mtx=new T.Matrix4();this.planes=new T.Frustum()
  this.depth=new Float32Array(W*H)
  this.xy=new Float64Array(12)
 }
 preparar(cam,objetos,sombra){
  this.depth.fill(Infinity)
  this.mtx.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
  this.planes.setFromProjectionMatrix(this.mtx)
  this.near=cam.near;this.far=cam.far;this.o=!!cam.isOrthographicCamera
  this.proyectadas=0;this.paredes=0
  for(const grupo of objetos){
   if(!grupo.caras.length||(sombra&&!grupo.cast)||!this.planes.intersectsBox(grupo.box))continue
   const side=sombra?grupo.shadowSide:grupo.side
   const dir=side===T.DoubleSide?0:(side===T.FrontSide?1:-1)*(grupo.flip?-1:1)
   for(const cara of grupo.caras){
    // Límite de trabajo de las caras que escriben el filtro. Nunca limita lo visible.
    const dist=(cara.x-cam.position.x)**2+(cara.y-cam.position.y)**2+(cara.z-cam.position.z)**2
    if(!this.o&&dist>Math.min(18000,440*cara.area))continue
    if(!this.planes.intersectsBox(cara.box))continue
    this.proyectadas++
    this.llenar(cara.pts,dir)
   }
  }
 }
 llenar(raw,dir){
  const r=this.mtx.elements,o=this.o,pts=this.xy
  let far=0,left=W,right=0,n=raw.length/3
  for(let k=0,i=0;k<raw.length;k+=3,i+=2){
    let x=raw[k],y=raw[k+1],z=raw[k+2]
    let w=o?1:r[3]*x+r[7]*y+r[11]*z+r[15]
    let depth=o?(r[2]*x+r[6]*y+r[10]*z+r[14]+1)*(this.far-this.near)*.5+this.near:w
    if(depth<this.near+.04||depth>this.far-.04)return
    if(depth>far)far=depth
    let u=pts[i]=W*.5*(1+(r[0]*x+r[4]*y+r[8]*z+r[12])/w)
    pts[i+1]=H*.5*(1+(r[1]*x+r[5]*y+r[9]*z+r[13])/w)
    if(left>u)left=u
    if(right<u)right=u
  }
  let begin=Math.max(0,Math.ceil(left+franja)),end=Math.min(W,Math.floor(right-franja))
  if(begin>=end)return
  let signo=0
  for(let k=0;k<2*n;k+=2){
   let j=(k+2)%(n*2),i=(j+2)%(n*2)
   let s=(pts[j]-pts[k])*(pts[i+1]-pts[k+1])-(pts[j+1]-pts[k+1])*(pts[i]-pts[k])
   if(!k)signo=dir||Math.sign(s)
   if(s*signo<.0005)return
  }
  this.paredes++
  // Semiplanos de cada arista. En toda la anchura de la celda se exige
  // que el borde inferior quede debajo y el superior encima.
  for(let x=begin;x<end;x++){
   let floor=0,ceil=H
   for(let k=0,j=n*2-2;k<n*2;j=k,k+=2){
     const dx=pts[k]-pts[j]
     if(Math.abs(dx)<1.e-10)continue
     const m=(pts[k+1]-pts[j+1])/dx,t=pts[j+1]+m*(x-pts[j])
     if(dx*signo>0)floor=Math.max(floor,t+Math.max(0,m)+franja*(1+Math.abs(m)))
     else ceil=Math.min(ceil,t+Math.min(0,m)-franja*(1+Math.abs(m)))
   }
   for(let i=Math.ceil(floor)*W+x,last=Math.floor(ceil)*W+x;i<last;i+=W)if(this.depth[i]>far)this.depth[i]=far
  }
 }
 ver(g){
  if(!this.planes.intersectsBox(g.box))return false
  if(!this.paredes)return true
  const p=g.pts,r=this.mtx.elements,o=this.o
  let left=W,right=0,bottom=H,top=0,zmin=this.far
  for(let k=0;k<24;k+=3){
    let x=p[k],y=p[k+1],z=p[k+2]
    let w=o?1:r[3]*x+r[7]*y+r[11]*z+r[15]
    let dist=o?(r[2]*x+r[6]*y+r[10]*z+r[14]+1)*(this.far-this.near)*.5+this.near:w
    if(dist<this.near+.04)return true
    if(dist<zmin)zmin=dist
    const u=W*.5*(1+(r[0]*x+r[4]*y+r[8]*z+r[12])/w)
    const v=H*.5*(1+(r[1]*x+r[5]*y+r[9]*z+r[13])/w)
    left=Math.min(left,u);right=Math.max(right,u);bottom=Math.min(bottom,v);top=Math.max(top,v)
  }
  const x0=Math.max(0,Math.floor(left-franja)),x1=Math.min(W,Math.ceil(right+franja))
  const y0=Math.max(0,Math.floor(bottom-franja)),y1=Math.min(H,Math.ceil(top+franja))
  for(let y=y0;y<y1;y++)for(let k=y*W+x0,j=y*W+x1;k<j;k++){
    if(this.depth[k]>=zmin-.025)return true
  }
  return false
 }
}
export function visibilidad(renderer,scene,camera){
 const vista=new Pantalla(),sol=new Pantalla(),cache=new WeakMap(),objetos=[]
 const api={activo:!new URLSearchParams(location.search).has('sinFiltro'),resumen:null}
 const draw=renderer.renderBufferDirect,memoria=memoriaSolar(renderer)
 // Three r170. El filtrado de la cámara nunca elimina por sí solo un objeto del mapa solar.
 const visible=lineasDeVision()
 // El filtro de las teselas exteriores usa solo su caja geométrica. Los índices
 // cambian con la distancia y no se reutilizan subrangos de otra retícula.
 const cajas=new WeakMap()
 function cubierta(m,geometry){
   if(!geometry.boundingBox)geometry.computeBoundingBox()
   let caja=cajas.get(geometry)
   if(!caja){
      const box=geometry.boundingBox.clone().applyMatrix4(m.matrixWorld)
      cajas.set(geometry,caja={box,pts:esquinas(box)})
   }
   return !vista.ver(caja)
 }
 let activo=false,solar=false,recogidos=false
 function recoger(){
   objetos.length=0
   scene.traverseVisible(m=>{
    if(!m.userData.fija||m.userData.indiceTemporal)return
    if(!cache.has(m))cache.set(m,datos(m))
    objetos.push(cache.get(m))
   })
   recogidos=true
 }
 // Lectura tras el dibujo. Incluso sin filtrado de caras, una pared
 // visible debe ocultar la etiqueta de lo que queda detrás de ella.
 api.linea=objetivo=>{
   if(!recogidos)recoger()
   return visible(camera.position,objetivo,objetos,camera.near)
 }
 scene.onBeforeRender=(render,s,cam)=>{
   recogidos=false
   activo=api.activo&&cam===camera
   if(!activo)return
   const t=performance.now()
   recoger();solar=false
   vista.preparar(cam,objetos,false)
   api.resumen={preparar:performance.now()-t,vista:{antes:0,tri:0,calls:0,caras:vista.proyectadas,oclusoras:vista.paredes},sol:{antes:0,tri:0,calls:0}}
   memoria.preparar(scene,objetos,api.resumen.sol)
 }
 scene.onAfterRender=()=>{activo=false}
 renderer.renderBufferDirect=function(cam,s,geometry,mat,m,group){
   if(activo&&s===null&&cam.isOrthographicCamera&&mat.isMeshDepthMaterial&&memoria.omitir(cam,m))return
   if(activo&&cam===camera&&(m.userData.exterior||m.userData.indiceTemporal)&&cubierta(m,geometry))return
   if(!activo||!m.userData.fija||m.userData.indiceTemporal||group||mat.wireframe||!cache.has(m))return draw.call(renderer,cam,s,geometry,mat,m,group)
   if(cam!==camera&&!solar){
    sol.preparar(cam,objetos,true);solar=true
    api.resumen.sol.caras=sol.proyectadas;api.resumen.sol.oclusoras=sol.paredes
   }
   const pantalla=cam===camera?vista:sol,stats=cam===camera?api.resumen.vista:api.resumen.sol
   const g=cache.get(m)
   stats.antes+=(geometry.index||geometry.attributes.position).count/3
   if(!pantalla.ver(g))return
   if(g.hojas.length<=1){
    stats.tri+=(geometry.index||geometry.attributes.position).count/3;stats.calls++
    return draw.call(renderer,cam,s,geometry,mat,m,group)
   }
   const {start,count}=geometry.drawRange
   let first=-1,last=0
   function enviar(){
    if(first<0)return
    geometry.setDrawRange(first,last-first)
    stats.tri+=(last-first)/3;stats.calls++
    draw.call(renderer,cam,s,geometry,mat,m,group)
    first=-1
   }
   try{
    for(const h of g.hojas){
     if(pantalla.ver(h)){
      if(first===-1)first=h.first
      last=h.end
     }else enviar()
    }
    enviar()
   }finally{geometry.setDrawRange(start,count)}
 }
 return api
}
