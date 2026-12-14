/** Intersecciones de los triángulos animados contra las caras de los
 * obstáculos de la simulación. La distancia al cilindro de Elvira usa una
 * proyección conservadora de la malla sobre el plano horizontal. */
import {banco,C,dist,wall,registro,revisar,cerrar,sueloVisual,offset}from '../../../Apoyo/Ramal/banco.mjs'
import {carasEn,closest}from '../../../../../PrototipoWeb/geo.js'
import {empezar,avanzar,lugares,planes,paso,marca}from './encerrar.mjs'
import fs from 'node:fs'
const archivo=s=>new URL(s,import.meta.url),{sqrt,min,max,abs}=Math
const titulo='Lomo, cinchas, aparejo y esquila'
function piezas(raiz){
 const g=[]
 function iterar(o,grupo){
  if(o.isMesh){
   const a=o.geometry.attributes.position.array,n=a.length/3
   g.push({o,n,a,nombre:o.name,grupo:grupo||o.name,i:o.geometry.index.array,xyz:new Float64Array(a.length),s:new Float64Array(n),u:new Float64Array(n)})
  }
  for(const k of o.children)iterar(k,o.name.startsWith('Saco ')?o.name:grupo)
 }
 iterar(raiz)
 return g
}
function transformar(g){
 const {o,a,xyz}=g,e=o.matrixWorld.elements
 let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity,z0=Infinity,z1=-Infinity
 for(let i=0;i<a.length;i+=3){
  const x=a[i],y=a[i+1],z=a[i+2]
  const X=xyz[i]=x*e[0]+y*e[4]+z*e[8]+e[12]
  const Y=xyz[i+1]=-(x*e[2]+y*e[6]+z*e[10]+e[14])
  const Z=xyz[i+2]=x*e[1]+y*e[5]+z*e[9]+e[13]
  x0=min(X,x0);x1=max(X,x1);y0=min(Y,y0);y1=max(Y,y1);z0=min(Z,z0);z1=max(Z,z1)
 }
 g.x0=x0;g.x1=x1;g.y0=y0;g.y1=y1;g.z0=z0;g.z1=z1
}
function distanciaArista(x,y,X,Y){
 const a=X-x,b=Y-y,k=max(0,min(1,-(x*a+y*b)/(a*a+b*b||1)))
 const u=x+k*a,v=y+k*b
 return u*u+v*v
}
function distanciaPersona(g,p,d){
 const {i,xyz:m}=g,x=p[0],y=p[1]
 if(x<g.x0-d||x>g.x1+d||y<g.y0-d||y>g.y1+d)return d
 let mm=d*d
 for(let j=0;j<i.length;j+=3){
  const a=3*i[j],b=3*i[j+1],c=3*i[j+2]
  const x1=m[a]-x,x2=m[b]-x,x3=m[c]-x,y1=m[a+1]-y,y2=m[b+1]-y,y3=m[c+1]-y
  if(min(x1,x2,x3)>d||max(x1,x2,x3)<-d||min(y1,y2,y3)>d||max(y1,y2,y3)<-d)continue
  const t1=x1*y2-x2*y1,t2=x2*y3-x3*y2,t3=x3*y1-x1*y3
  if(min(t1,t2,t3)>0||max(t1,t2,t3)<0)return 0
  mm=min(mm,distanciaArista(x1,y1,x2,y2),distanciaArista(x2,y2,x3,y3),distanciaArista(x3,y3,x1,y1))
 }
 return sqrt(mm)
}
// La proyección 2D es conservadora en una ladera. Si el disco se interpone,
// secciona contra las dos tapas horizontales del cilindro para resolverlo.
function tapa(poly,z,arriba){
 const q=[]
 let anterior=poly.at(-1)
 for(const a of poly){
  const dentro=(a[2]>=z)===arriba,antes=(anterior[2]>=z)===arriba
  if(dentro!==antes){
   const u=(z-anterior[2])/(a[2]-anterior[2])
   q.push([anterior[0]+u*(a[0]-anterior[0]),anterior[1]+u*(a[1]-anterior[1]),z])
  }
  if(dentro)q.push(a)
  anterior=a
 }
 return q
}
function distancia3(g,p,z0,z1,d){
 const {i,xyz:m}=g,x=p[0],y=p[1]
 if(g.z1<z0||g.z0>z1||x<g.x0-d||x>g.x1+d||y<g.y0-d||y>g.y1+d)return d
 const puntos=a=>[m[a]-x,m[a+1]-y,m[a+2]]
 let mm=d*d
 for(let j=0;j<i.length;j+=3){
  const a=3*i[j],b=3*i[j+1],c=3*i[j+2]
  if(min(m[a+2],m[b+2],m[c+2])>z1||max(m[a+2],m[b+2],m[c+2])<z0)continue
  const p=tapa(tapa([puntos(a),puntos(b),puntos(c)],z0,true),z1,false)
  let anterior=p.at(-1),menor=Infinity,mayor=-Infinity,suma=0
  for(const [u,v]of p){
   const [r,s]=anterior,cross=r*v-s*u
   suma+=cross;menor=min(menor,cross);mayor=max(mayor,cross)
   mm=min(mm,distanciaArista(r,s,u,v))
   anterior=[u,v]
  }
  if(abs(suma)>1e-14&&(menor>=0||mayor<=0))return 0
 }
 return sqrt(mm)
}
function porAltura(w,fig,i,aparente,pieza){
 const {p,m,ma}=w.data
 const a=sueloVisual(p),b=sueloVisual(m),h=1.84
 const pendiente=(sueloVisual(offset(m,ma,.35))-sueloVisual(offset(m,ma,-.35)))/.70
 let d=3,parte
 for(const g of fig)if(g.o.visible){
  const q=distancia3(g,p,a,a+h,d)
  if(q<d){d=q;parte=g.nombre}
 }
 return {i,sueloP:a,sueloM:b,altura:h,pendiente,pieza,aparente:aparente-C.radioElvira,parte,
  corta:d<C.radioElvira,despeje:d-C.radioElvira,tope:d===3,...marca(i,w)}
}
function borde(e,d){
 const a=e.a,b=e.b,x0=min(a[0],b[0]),y0=min(a[1],b[1]),x1=max(a[0],b[0]),y1=max(a[1],b[1])
 const l=dist(a,b),ux=(b[0]-a[0])/l,uy=(b[1]-a[1])/l
 const signo=Math.sign((d.m[1]-a[1])*ux-(d.m[0]-a[0])*uy)||1
 return {e,a,x0,y0,x1,y1,l,ux,uy,signo}
}
function cortaSegmento(x0,y0,x1,y1,l,abajo,arriba){
 if(max(x0,x1)<0||min(x0,x1)>l||max(y0,y1)<abajo||min(y0,y1)>arriba)return false
 const a=x1-x0,b=y1-y0
 let iz=0,de=1
 if(a!==0){
  const i=-x0/a,j=(l-x0)/a
  iz=max(iz,min(i,j));de=min(de,max(i,j))
 }
 if(b!==0){
  const i=(abajo-y0)/b,j=(arriba-y0)/b
  iz=max(iz,min(i,j));de=min(de,max(i,j))
 }
 return iz<=de
}
function cortar(g,b,acum){
 const {e,a,x0,y0,x1,y1,l,ux,uy,signo}=b
 if(g.x0>x1||g.y0>y1||g.x1<x0||g.y1<y0||g.z0>e.top||g.z1<e.bottom)return
 const {n,xyz:p,u,s,i}=g
 let m=Infinity,M=-Infinity,invasion=0
 for(let j=0;j<n;j++){
  const x=p[3*j]-a[0],y=p[3*j+1]-a[1],z=p[3*j+2]
  const t=u[j]=x*ux+y*uy,v=s[j]=signo*(y*ux-x*uy)
  if(t>=0&&t<=l&&z>=e.bottom&&z<=e.top)invasion=max(invasion,-v)
  m=min(m,v);M=max(M,v)
 }
 if(m>=0||M<=0)return
 let cortes=0
 for(let j=0;j<i.length;j+=3){
  let a=i[j],b=i[j+1],c=i[j+2]
  if(min(s[a],s[b],s[c])>=0||max(s[a],s[b],s[c])<=0)continue
  if((s[a]<0)===(s[b]<0)){const v=c;c=a;a=v}
  else if((s[a]<0)===(s[c]<0)){const v=b;b=a;a=v}
  const d=s[a]/(s[a]-s[b]),f=s[a]/(s[a]-s[c])
  const x0=u[a]+(u[b]-u[a])*d,x1=u[a]+(u[c]-u[a])*f
  const h=p[3*a+2]
  const y0=h+(p[3*b+2]-h)*d,y1=h+(p[3*c+2]-h)*f
  if(cortaSegmento(x0,y0,x1,y1,l,e.bottom,e.top))cortes++
 }
 if(cortes)acum(e,g,cortes,invasion)
}
function recorrer(k,nombre){
 const w=empezar(k),d=w.data,st=banco(),actor=st.nodes.mula,fig=piezas(actor)
 const r={k,nombre,lugar:lugares[k].nombre,acciones:[],casos:{},tics:0,pruebas:0,cruces:0,aproximacion:1,
  interseccion:0,hueco:0,acompanar:0,crucesRigidos:0,rigida:1,huecoRigido:0,contactos:registro()}
 for(let j=0;j<planes[nombre].fin;j++){
  avanzar(w,k,nombre,j,r.acciones)
  st.pisadas.avanzar(w);w.camera(paso,false,false)
  if(j%2===1){
   st.draw(w,paso*2,false,true);revisar(st,w,r.contactos,j+1)
  }
  actor.updateMatrixWorld(true);r.tics++
  let cruce=false,duro=false;const actual=new Set()
  const acum=(e,g,n,v)=>{
   cruce=true;if(g.nombre!=='Cola')duro=true
   const id=e.id+'/'+g.nombre
   const q=r.casos[id]??={pared:e.id,pieza:g.nombre,caras:0,tics:0,primero:j+1,ultimo:j+1,maximo:-1}
   if(!actual.has(id)){q.tics++;actual.add(id)}
   q.caras+=n;q.ultimo=j+1
   if(v>q.maximo){q.maximo=v;q.marca=marca(j+1,w);q.borde=[e.a,e.b]}
   r.interseccion=max(r.interseccion,v)
  }
  const bordes=[]
  for(const e of carasEn(d.m))if(e.mode>=0&&dist(closest(d.m,e.a,e.b),d.m)<2)bordes.push(borde(e,d))
  let minima=.58,pieza='',cota=.58,rigida=''
  for(const g of fig){
   if(!g.o.visible)continue
   transformar(g)
   const q=distanciaPersona(g,d.p,cota)
   if(q<cota&&g.nombre!=='Cola'){cota=q;rigida=g.nombre}
   if(q<minima){minima=q;pieza=g.nombre}
   for(const b of bordes)cortar(g,b,acum)
   r.pruebas+=g.i.length/3
  }
  if(cruce)r.cruces++
  if(duro)r.crucesRigidos++
  if(cota<C.radioElvira)r.huecoRigido++
  if(cota-C.radioElvira<r.rigida){r.rigida=cota-C.radioElvira;r.cercaRigida={pieza:rigida,...marca(j+1,w)}}
  if(minima-C.radioElvira<r.aproximacion){
   r.aproximacion=minima-C.radioElvira;r.masCerca={pieza,...marca(j+1,w)}
  }
  if(minima<C.radioElvira){
   r.hueco++
   if(d.s.ramal)r.acompanar++
   if(process.env.ALTURA)(r.pruebasAltura??=[]).push(porAltura(w,fig,j+1,minima,pieza))
  }
 }
 cerrar(r.contactos)
 console.log(k,nombre,r.cruces,+r.interseccion.toFixed(4),r.hueco,+r.aproximacion.toFixed(4),r.masCerca.pieza,r.contactos.oculta)
 return r
}
const casos=[]
for(const k of (process.env.LUGARES||lugares.map((_,i)=>i).join(',')).split(',').map(Number))
 for(const nombre of (process.env.PLANES||Object.keys(planes).join(',')).split(',')){
  casos.push(recorrer(k,nombre))
  fs.writeFileSync(archivo(process.env.SALIDA||'Volumen.json'),JSON.stringify(casos,(k,v)=>typeof v==='number'?+v.toFixed(8):v,2)+'\n')
 }
