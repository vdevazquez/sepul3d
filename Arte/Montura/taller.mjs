/**
 * Banco de formas y articulaciones de Montura.
 * Unidades en metros. Y es vertical, -Z el avance, X el costado derecho.
 * La pose de referencia está en el espacio del animal, sin desplazamiento.
 */
import * as T from '../../PrototipoWeb/node_modules/three/build/three.module.js'
export {T}
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion()
export const X=V(1),Y=V(0,1),Z=V(0,0,1),bajo=V(0,-1),tau=2*Math.PI
export const tope=(x,l=0,h=1)=>Math.max(l,Math.min(x,h))
export const mezclar=(a,b,t)=>a+(b-a)*t
export function suave(t,a=0,b=1){t=tope((t-a)/(b-a));return t*t*(3-2*t)}
export const ang=(a,b,c,orden='YXZ')=>Q().setFromEuler(new T.Euler(a,b,c,orden))
export const rumbo=a=>Q().setFromAxisAngle(Y,-a)
export const diferencia=a=>Math.atan2(Math.sin(a),Math.cos(a))
export const vector=p=>p.isVector3?p:V(...p)
export const giro=(u,v)=>Q().setFromUnitVectors(u.clone().normalize(),v.clone().normalize())
export function perpendicular(v,u){
 const a=v.clone().addScaledVector(u,-v.dot(u))
 if(a.lengthSq()<1e-10)return perpendicular(Math.abs(u.x)>.7?Y:X,u)
 return a.normalize()
}
// Solución exacta del triángulo con una dirección preferente del codo o rodilla.
export function bisagra(inicio,fin,a,b,polo){
 const d=fin.clone().sub(inicio),l=d.length()
 const ancho=tope(l,Math.abs(a-b)+1e-6,a+b-1e-6)
 if(l<1e-9)d.set(0,-1,0);else d.divideScalar(l)
 const h=(a*a-b*b+ancho*ancho)/(2*ancho),r=Math.sqrt(Math.max(0,a*a-h*h))
 const c=inicio.clone().addScaledVector(d,h).addScaledVector(perpendicular(polo,d),r)
 return {c,extremo:inicio.clone().addScaledVector(d,ancho),error:l-ancho,alcance:l}
}
// Los nudos se expresan en el espacio del modelo. Solo al escribir la pose de
// Three.js pasan al espacio de cada padre. Se conserva la jerarquía en el GLB.
class Nudo {
 constructor(i,nombre,padre,o){
  this.i=i;this.nombre=nombre;this.padre=padre
  this.b=new T.Bone();this.b.name=nombre
  this.o=vector(o).clone()
  this.p=this.o.clone();this.q=Q()
 }
 punto(a,b,c){return V(a,b,c).sub(this.o).applyQuaternion(this.q).add(this.p)}
 local(a,b,c){return V(a,b,c).applyQuaternion(this.q).add(this.p)}
 mover(p,q){this.p.copy(p);this.q.copy(q);return this}
 heredar(extra){
  const par=this.padre
  this.p.copy(this.o).sub(par.o).applyQuaternion(par.q).add(par.p)
  this.q.copy(par.q);if(extra)this.q.multiply(extra)
  return this
 }
 orientar(a,b,base,ref=Q()){
  const u=base.clone().applyQuaternion(ref).normalize(),v=b.clone().sub(a).normalize()
  this.p.copy(a);this.q.setFromUnitVectors(u,v).multiply(ref)
  return this
 }
}
export class Esqueleto {
 constructor(nombre){
  this.nombre=nombre;this.nudos=[];this.porNombre={}
  this.raiz=this.crear('Raiz_'+nombre,null,V())
 }
 crear(nombre,padre,o){
  if(this.porNombre[nombre])throw Error('Articulación duplicada '+nombre)
  const n=new Nudo(this.nudos.length,nombre,padre,o)
  if(padre)padre.b.add(n.b)
  this.nudos.push(n);this.porNombre[nombre]=n
  return n
 }
 actualizar(){
  const qi=Q()
  for(const n of this.nudos){
   const b=n.b,h=n.padre
   if(h){
    qi.copy(h.q).invert()
    b.position.subVectors(n.p,h.p).applyQuaternion(qi)
    b.quaternion.copy(qi).multiply(n.q)
   }else{b.position.copy(n.p);b.quaternion.copy(n.q)}
  }
 }
 montar(g,material){
  this.actualizar()
  const m=new T.SkinnedMesh(g,material)
  m.name=this.nombre;m.add(this.raiz.b)
  m.updateMatrixWorld(true)
  m.bind(new T.Skeleton(this.nudos.map(n=>n.b)))
  m.frustumCulled=false;m.castShadow=m.receiveShadow=true
  this.objeto=m
  return m
 }
}
export const pesos=(a,b,f)=>f<=.00001?a:f>=.99999?b:[[a,1-f],[b,f]]
const tintas=new Map()
export function color(c){
 if(c.isColor)return c
 if(!tintas.has(c))tintas.set(c,new T.Color(c))
 return tintas.get(c)
}
// Una superficie indexada con colores lineales. La etiqueta de oficio es
// exclusiva de la vista web y el color horneado sirve también en Blender y UE.
export const PELO=1,CRIN=2,CUERO=3,PAÑO=4,BRONCE=5,OJO=6
export class Taller {
 constructor(){
  this.pos=[];this.tonos=[];this.caras=[];this.j=[];this.w=[];this.tipo=[];this.n0=[]
  this.lotes=[];this.nombre='Sin asignar';this.et=0
 }
 grupo(nombre,tipo=0){this.nombre=nombre;this.et=tipo;this.lotes.push([nombre,this.pos.length/3,this.caras.length/3]);return this}
 punto(centro,c,peso,l=1,tipo=this.et,norm){
  const p=vector(centro),rgb=color(c),i=this.pos.length/3
  this.pos.push(p.x,p.y,p.z)
  this.tonos.push(...[rgb.r,rgb.g,rgb.b].map(x=>tope(x*l)))
  this.tipo.push(tipo)
  if(norm)this.n0.push([i,norm.clone()])
  if(!Array.isArray(peso)){
   this.j.push(peso.i,0,0,0);this.w.push(1,0,0,0)
  }else{
   const total=peso.reduce((s,[,f])=>s+f,0)
   if(!(total>0&&peso.length<=4))throw Error('Pesos de malla incorrectos')
   for(let k=0;k<4;k++){
    const [n,f]=peso[k]||[null,0]
    this.j.push(n?.i??0);this.w.push(f/total)
   }
  }
  return i
 }
 tri(i,j,k,inv=false){if(inv)this.caras.push(i,k,j);else this.caras.push(i,j,k)}
 coser(a,b,n,rev=false,cerrar=true){
  for(let i=0;i<n-(cerrar?0:1);i++){
   const j=(i+1)%n
   this.tri(a+i,a+j,b+j,rev);this.tri(a+i,b+j,b+i,rev)
  }
 }
 tapa(a,n,rev){
  for(let j=1;j<n-1;j++)this.tri(a,a+j,a+j+1,rev)
 }
 // Secciones elípticas XY desde el frente a la grupa (Z creciente)
 // o XZ desde el vientre a la cruz (Y creciente).
 filas(lista,n,c,p,f={},dir='y'){
  const inicial=this.pos.length/3
  let prev
  for(let i=0;i<lista.length;i++){
   const [x,y,z,rx,ry,peso=p,col=c,l=1]=lista[i],a=this.pos.length/3
   for(let j=0;j<n;j++){
    const t=tau*j/n,s=Math.sin(t),u=Math.cos(t)
    const v=dir==='y'?V(x+rx*u,y,z-ry*s):V(x+rx*u,y+ry*s,z)
    const d={v,c:col,l,p:peso,t,s,u,i,j,k:i/(lista.length-1),tipo:this.et}
    f.editar?.(d)
    this.punto(v,d.c,d.p,d.l,d.tipo)
   }
   if(i)this.coser(prev,a,n,!!f.invertir)
   prev=a
  }
  if(!f.abierto){
   this.tapa(inicial,n,!f.invertir)
   this.tapa(prev,n,!!f.invertir)
  }
 }
 bola(centro,r,c,p,q=Q(),n=12,k=8,brillo=1){
  const o=vector(centro),es=vector(r),g=new T.SphereGeometry(1,n,k)
  const pos=g.attributes.position,a=this.pos.length/3
  for(let i=0;i<pos.count;i++){
   const u=V().fromBufferAttribute(pos,i)
   const normal=u.clone().divide(es).normalize().applyQuaternion(q)
   this.punto(u.multiply(es).applyQuaternion(q).add(o),c,p,brillo,this.et,normal)
  }
  for(const i of g.index.array)this.caras.push(a+i)
  g.dispose()
 }
 // Cordón o correa orientada por transporte paralelo. El plano transversal
 // permanece alineado al cambiar la curvatura. Los extremos están cerrados.
 cordon(puntos,r,c,p,n=7,op={}){
  const lista=puntos.map(vector),a=this.pos.length/3
  let u=op.eje||X,prev
  for(const [i,o] of lista.entries()){
   const t=i/(lista.length-1)
   const d=lista[Math.min(i+1,lista.length-1)].clone().sub(lista[Math.max(0,i-1)]).normalize()
   u=perpendicular(u,d)
   const v=d.clone().cross(u).normalize()
   const radio=typeof r==='function'?r(t,i):r
   const [ru,rv]=Array.isArray(radio)?radio:[radio,radio]
   const b=this.pos.length/3
   for(let j=0;j<n;j++){
    const s=tau*j/n
    this.punto(o.clone().addScaledVector(u,ru*Math.cos(s)).addScaledVector(v,rv*Math.sin(s)),
     typeof c==='function'?c(t,i,j):c,typeof p==='function'?p(t,i,j):p,(op.luz??1)*(j%2&&op.trenzado ? .83 : 1))
   }
   if(i)this.coser(prev,b,n)
   prev=b
  }
  if(!op.abierto){this.tapa(a,n,true);this.tapa(prev,n,false)}
 }
 aro(o,u,v,r,c,p,n=18,k=6){
  const centro=vector(o),a=vector(u),b=vector(v)
  const puntos=Array.from({length:n+1},(_,i)=>centro.clone().addScaledVector(a,Math.cos(i*tau/n)).addScaledVector(b,Math.sin(i*tau/n)))
  this.cordon(puntos,r,c,p,k,{eje:a.clone().cross(b).normalize(),abierto:true})
 }
 // Reutiliza una pieza rígida del reparto en su coordenada de articulación.
 injerto(mesh,p,tipo=0){
  const g=mesh.geometry,{position,color,normal}=g.attributes,a=this.pos.length/3
  for(let i=0;i<position.count;i++){
   const c=new T.Color().fromBufferAttribute(color,i)
   this.punto(V().fromBufferAttribute(position,i).add(p.o),c,p,1,tipo,V().fromBufferAttribute(normal,i))
  }
  for(const i of g.index.array)this.caras.push(a+i)
 }
 cerrar(){
  const g=new T.BufferGeometry()
  const add=(nombre,data,tamano,formato=T.Float32BufferAttribute)=>g.setAttribute(nombre,new formato(data,tamano))
  add('position',this.pos,3);add('color',this.tonos,3);add('skinIndex',this.j,4,T.Uint16BufferAttribute)
  add('skinWeight',this.w,4);add('oficio',this.tipo,1)
  g.setIndex(this.caras);g.computeVertexNormals()
  const normales=g.attributes.normal
  for(const [i,n] of this.n0)normales.setXYZ(i,n.x,n.y,n.z)
  for(let i=0;i<normales.count;i++){
   const n=V().fromBufferAttribute(normales,i)
   if(n.lengthSq()<.5)normales.setXYZ(i,0,1,0)
  }
  // Las esferas UV de Three reservan dos vértices en sus polos sin
  // triángulos. Descartarlos mantiene idéntico el orden del GLB y del taller.
  const indice=new Uint32Array(normales.count+1)
  for(const i of this.caras)indice[i+1]=1
  for(let i=1;i<indice.length;i++)indice[i]+=indice[i-1]
  if(indice.at(-1)!==normales.count){
   for(const a of Object.values(g.attributes)){
    const d=a.array,m=a.itemSize
    for(let i=0;i<normales.count;i++)if(indice[i]!==i&&indice[i+1]!==indice[i]){
     for(let j=0;j<m;j++)d[indice[i]*m+j]=d[i*m+j]
    }
    a.count=indice.at(-1);a.array=d.slice(0,a.count*m)
   }
   for(let i=0;i<g.index.count;i++)g.index.array[i]=indice[g.index.array[i]]
  }
  g.userData.lotes=this.lotes.map(([id,v,t])=>[id,indice[v],t])
  return g
 }
}
export function superficie(nombre){
 const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.83,metalness:.015})
 m.name=nombre
 m.onBeforeCompile=s=>{
  const vars='varying vec3 origenPelo; varying float acabadoMontura;\n'
  s.vertexShader=vars+'attribute float oficio;\n'+s.vertexShader.replace('#include <begin_vertex>',
   '#include <begin_vertex>\n origenPelo=position; acabadoMontura=oficio;')
  s.fragmentShader=vars+s.fragmentShader
  s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`
   #include <color_fragment>
   vec3 u=origenPelo;
   float m=acabadoMontura;
   float v=1.-smoothstep(3.,6.5,length(vViewPosition));
   float fibra=.0;
   // Filtrado por la huella de cada píxel. Evita las bandas de frecuencia
   // falsa que aparecen sobre el pecho y la grupa al alejar la cámara.
   vec3 huella=fwidth(u);
   if(m>.5&&m<2.5){
     float d=m>1.5?u.y:u.z-.36*u.y;
     vec2 e=vec2(u.z-.32*u.y,u.x+.14*d+.006*sin(22.*d+u.x*13.));
     float w=length(huella);
     float lenta=sin(163.*e.y+4.*cos(27.*e.x)+2.*sin(18.*u.x));
     float rapida=sin(435.*e.y+4.*sin(141.*e.x)+u.z*28.);
     fibra=(.038*lenta*(1.-smoothstep(.007,.018,w))
           +.061*rapida*(1.-smoothstep(.0022,.008,w)))*v;
   }
   if(m>3.5&&m<4.5){
     vec2 st=u.xy+vec2(.34*u.z,.05*u.x);
     fibra=v*(1.-smoothstep(.0012,.0038,length(huella)))*(.067*sin(1030.*st.x+32.*st.y)+.066*cos(877.*st.y));
   }
   diffuseColor.rgb*=1.+fibra;`)
  s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   if(m>.5&&m<1.5)roughnessFactor=.56;
   if(m>1.5&&m<2.5)roughnessFactor=.50;
   if(m>2.5&&m<3.5)roughnessFactor=.65;
   if(m>4.5&&m<5.5)roughnessFactor=.32;
   if(m>5.5)roughnessFactor=.22;`)
 }
 m.customProgramCacheKey=()=> 'Montura_1'
 return m
}
