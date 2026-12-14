// Recuperación de partidas anteriores al cerramiento de España 19.
// Mantiene el lado de la calle, el ramal y la carga de la mula.
import contornos from './contornos.json' with {type:'json'}
import C from './control.json' with {type:'json'}
import {dist,closest,wall,height,onStairs,clear,invadido} from './geo.js'
import {cuello,hueco} from './contactoMula.js'

const fondo=contornos.filter(c=>c.id==='Sur19'&&c.elemento?.startsWith('España 19 · '))
const margen=.0005,radios=[C.radioElvira-margen,C.radioMula-margen]
const lmin=C.radioElvira+C.radioMula-margen
function toca(p,r){
 if(p[0]<71.9||p[0]>79.9||p[1]<-47.8||p[1]>-42.4)return false
 const z=height(p)+1.84
 return fondo.some(c=>c.Zinferior<=z&&c.puntos.some((a,i,v)=>dist(p,closest(p,a,v[(i+1)%v.length]))<r))
}
function libre(p,r){return !wall(p,r,true)&&!invadido(p,r)&&!onStairs(p)}
export function salvarSoportal(d,ajustar){
 if(!d.lab||!fondo.length)return false
 if(!toca(d.p,radios[0])&&!toca(d.m,radios[1]))return false
 // Fuera del alcance mutuo se aplica el ajuste individual para mobiliario.
 if(!d.s.ramal&&dist(d.p,d.m)>3.65)return false
 const holguraInicial=hueco(d.p,cuello(d.m,d.ma))
 const cuelloMin=Math.min(0,Math.max(-margen,holguraInicial-1e-9))
 const centroMin=Math.max(lmin,Math.min(C.radioElvira+C.radioMula,dist(d.p,d.m)-1e-9))
 function cuelloLibre(p,m,ma){
  const testera=cuello(m,ma),r=testera[1]-margen
  return hueco(p,testera)>=cuelloMin&&libre(testera[0],r)&&libre(testera[3].extremo,r)&&
    clear(testera[0],testera[3].extremo,r,true)
 }
 const contactoAnterior=holguraInicial<-margen
 function intento(p,m){
  const L=dist(p,m)
  if(L<centroMin||d.s.ramal&&L>3.15)return false
  let angulo=d.ma
  // Una posición heredada podía contener ya un contacto del hocico con
  // Elvira. Solo en ese caso se busca primero un pequeño giro de salida.
  if(contactoAnterior){
   if(!libre(p,radios[0])||!libre(m,radios[1]))return false
   let giro=0
   for(let i=0;i<=32&&!giro;i++)for(const signo of [1,-1]){
    if(cuelloLibre(p,m,d.ma+signo*i*Math.PI/32)){
     angulo=d.ma+signo*i*Math.PI/32
     giro=1
     break
    }
   }
   if(!giro)return false
  }else if(!cuelloLibre(p,m,angulo)||!libre(p,radios[0])||!libre(m,radios[1]))return false
  if(d.s.ramal&&!clear(p,m,.06,true))return false
  if(Math.abs(height(p)-height(d.p))>=.75||Math.abs(height(m)-height(d.m))>=.75||
     !clear(d.p,p,.045,false)||!clear(d.m,m,.045,false))return false
  d.p=p;d.m=m;d.ma=angulo
  if(!d.hilo)d.trail=[]
  delete d.impulso
  return true
 }
 const p=ajustar(d.p,radios[0],false),m=ajustar(d.m,radios[1],true)
 if(intento(p,m))return true
 // Primero trasladar la pareja sin girarla, perpendicularmente al plano
 // de la pared. La primera arista del zócalo está orientada de este a oeste.
 const [a,b]=fondo[0].puntos,L=dist(a,b),tx=(b[0]-a[0])/L,ty=(b[1]-a[1])/L
 const mover=(q,h,t)=>[q[0]+h*ty+t*tx,q[1]-h*tx+t*ty]
 for(let i=1;i<=42;i++){
  const u=mover(d.p,i*.01,0),v=mover(d.m,i*.01,0)
  if(intento(u,v))return true
 }
 // Una basa puede impedir la traslación paralela. Ensayar también pequeños
 // desplazamientos tangentes junto al mismo paño, empezando por los menores.
 for(let k=0;k<=24;k++)for(const t of k?[k*.025,-k*.025]:[0]){
  for(let i=0;i<=18;i++){
   const u=mover(d.p,i*.025,t),v=mover(d.m,i*.025,t)
   if(intento(u,v))return true
   if(intento(u,m))return true
   if(intento(p,v))return true
  }
 }
 return false
}
