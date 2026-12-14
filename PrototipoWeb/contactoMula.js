// Envolvente independiente de la cámara y de la pose de dibujo, en metros.
// Véase Pruebas/Figuras/Continuidad/Hilo/Perfil.json para la medición.
import {wallTramo,wall,clear,move,height,closest,dist,lerp,clamp} from './geo.js'
import C from './control.json' with {type:'json'}
export const radioTestera=.365,contacto=radioTestera+C.radioElvira
export function cuello(m,ma){
 const x=Math.sin(ma),y=Math.cos(ma)
 const eje=t=>[m[0]+x*t,m[1]+y*t]
 const dz=height(eje(.35))-height(eje(-.35))
 // La cabeza avanza al bajar. En pendientes fuertes se limita la estimación
 // al intervalo medido sobre la malla, para no atravesar la raíz del cuerpo.
 const t=Math.atan(clamp(dz/.7,-.30,.30)),c=Math.cos(t),s=Math.sin(t)
 const grupa=[eje(-.25),.365,1.54,{extremo:eje(-Math.max(.61,.648*c+1.093*s))}]
 const flanco=[eje(-.135-1.2*s),.595,1.52,{extremo:eje(.135-1.2*s)}]
 return [eje(.45*c-1.12*s),radioTestera,2.18,{extremo:eje(1.11*c-1.30*s),grupa,flanco}]
}
export function hueco(p,v){
 return dist(p,closest(p,v[0],v[3].extremo))-contacto
}
export function despeje(p,v){
 const g=v[3].grupa,f=v[3].flanco
 return Math.min(dist(p,closest(p,v[0],v[3].extremo))-contacto,
   dist(p,closest(p,g[0],g[3].extremo))-g[1]-C.radioElvira,
   dist(p,closest(p,f[0],f[3].extremo))-f[1]-C.radioElvira)
}
// Las dos mitades de la mula giran alrededor del centro. Una pared puede
// dejar pasar el disco y cortar la cabeza o la grupa al cambiar de sentido.
function espacio(v,lab,extra=0){
 let mejor=null
 for(const pieza of extensiones(v)){
  const [a,r,,e]=pieza
  const h=wallTramo(a,e.extremo,r+extra,lab)
  if(h&&(!mejor||h.d-r<mejor.holgura)){
   const q=closest(h.c,a,e.extremo)
   mejor={holgura:h.d-r,c:h.c,q}
  }
 }
 return mejor
}
function extensiones(v){
 return [v,v[3].grupa,v[3].flanco]
}
export function orientar(d,meta,paso){
 const delta=Math.atan2(Math.sin(meta-d.ma),Math.cos(meta-d.ma))
 let sentido=Math.sign(delta)
 if(Math.abs(delta)>1.72&&paso>0&&wall(d.m,1.94,d.lab)){
  const coste=h=>{
   let q=.24
   for(const f of [.47,.91,1.28]){
    const cerca=espacio(cuello(d.m,d.ma+h*f),d.lab,.24)
    if(cerca)q=Math.min(q,cerca.holgura)
   }
   return q
  }
  const preferido=coste(sentido)
  if(preferido<.025&&coste(-sentido)>preferido+.07)sentido=-sentido
 }
 return d.ma+sentido*Math.min(Math.abs(delta),paso)
}
// Si hay que ganar sitio, un paso lateral precede o acompaña el giro. La
// velocidad se limita al paso de la mula. Se comprueban de nuevo la cara,
// la arriera, el disco, los peldaños y la cuerda antes de aceptar el avance.
export function admitir(d,actual,propuesta,antes,dt,solidos){
 const delta=d.ma-actual
 const cerca=dt&&d.s.ramal&&wall(d.m,1.95,d.lab)
 const tope=Math.min(.0001,despeje(d.p,antes))
 const previo=cerca&&espacio(antes,d.lab)
 const margen=previo?previo.holgura:0
 const pasa=(p,t)=>{
  const v=cuello(p,t)
  if(despeje(d.p,v)<tope)return false
  const h=cerca&&espacio(v,d.lab)
  return !h||h.holgura>=margen
 }
 if(pasa(propuesta,d.ma))return propuesta
 if(cerca){
  const h=espacio(cuello(propuesta,d.ma),d.lab)
  if(h&&h.holgura<margen){
   const [x,y]=dist(h.q,h.c)<.00001?d.m:h.q
   const dx=x-h.c[0],dy=y-h.c[1]
   const escala=Math.min(.72*dt,.004-h.holgura)/(Math.hypot(dx,dy)||1)
   const a=propuesta[0]+dx*escala-d.m[0],b=propuesta[1]+dy*escala-d.m[1]
   const limite=Math.min(1,Math.max(.72*dt,dist(propuesta,d.m))/(Math.hypot(a,b)||1))
   const otra=move(d.m,[d.m[0]+a*limite,d.m[1]+b*limite],C.radioMula,d.lab,[...solidos,[d.p,C.radioElvira,1.7]],true)
   if(dist(otra,d.p)<=3.15&&clear(otra,d.p,.06,d.lab))propuesta=otra
   if(pasa(propuesta,d.ma))return propuesta
  }
 }
 let valido=0,fuera=1
 for(let i=0;i<10;i++){
  const u=(valido+fuera)*.5
  if(pasa(lerp(d.m,propuesta,u),actual+delta*u))valido=u
  else fuera=u
 }
 d.ma=actual+delta*valido
 return lerp(d.m,propuesta,valido)
}
