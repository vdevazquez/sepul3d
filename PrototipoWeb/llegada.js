// Llegada libre de la recua, anterior al punto cero del recorrido de control.
// Dos últimos segmentos de OSM 35913295 y continuidad en 292739224, a la
// precisión centimétrica del archivo del autor. No mueve los ejes de ensayo.
import {path,access,trigo,main,height,dist,wall,lerp} from './geo.js'
export const calle=path([...access.points.slice(0,3).reverse(),...trigo.slice(1)])
export const previo=calle.s[2],maxGrupos=36,pasoGrano=.80,gravedad=9.80665
export const llegada={
 at:k=>calle.at(previo+k),
 near:p=>{const q=calle.near(p);q.m-=previo;return q}
}
const direccion=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1])
const local=(p,a,x,z)=>[p[0]+Math.cos(a)*x-Math.sin(a)*z,p[1]-Math.sin(a)*x-Math.cos(a)*z]
export function entrar(d){
 d.m=calle.at(0);d.ma=direccion(d.m,calle.at(.4))
 d.p=[13.25,-45.59];d.a=d.yaw=-.86;d.pitch=.22
 d.hilo={resta:previo,distancia:0}
 return d
}
export function validarHilo(d,punto){
 if(d.hilo===undefined)return true // Las partidas anteriores conservan sus indicios.
 const {resta,distancia,vuelo}=d.hilo??{}
 const cuadra=p=>punto(p)&&calle.near(p).d<3.1
 return Number.isFinite(resta)&&resta>=0&&resta<=previo+1e-8&&
     Number.isFinite(distancia)&&distancia>=0&&distancia<=pasoGrano+.03&&
     d.trail.length<=maxGrupos&&d.trail.every(cuadra)&&(!vuelo||
       (d.trail.length<maxGrupos&&cuadra(vuelo.origen)&&cuadra(vuelo.fin)&&
       dist(vuelo.origen,vuelo.fin)<.95&&Number.isFinite(vuelo.t)&&vuelo.t<=d.t+1e-7&&
       Number.isFinite(vuelo.z)&&Math.abs(vuelo.z-height(vuelo.origen))<2.4&&
       Number.isFinite(vuelo.duracion)&&vuelo.duracion>.23&&vuelo.duracion<.75))
}
export function pista(d){
 let p=null,j=-1,m=Infinity
 for(let i=0;i<d.trail.length;i++){
   const a=dist(d.p,d.trail[i])
   if(a<m){p=d.trail[i];j=i;m=a}
 }
 return {p,j}
}
// El origen está en la costura inferior de la cubierta vieja. La posición
// de impacto conserva parte del avance de la mula y la dispersión del lote.
// Altura y gravedad son métricas. La dispersión se restringe al pavimento.
function desprender(d,p,velocidad){
 const k=d.trail.length
 const origen=local(p,d.ma,.353,.255),z=height(p)+1.130
 const deriva=.076+.038*Math.sin((k+1)*1.94)
 let tiempo=.47,fin
 for(let i=0;i<4;i++){
  fin=local(origen,d.ma,deriva,-.80*velocidad*tiempo)
  if(wall(fin,.21,d.lab))fin=lerp(origen,p,.32)
  tiempo=Math.sqrt(2*Math.max(.3,z-height(fin))/gravedad)
 }
 return {origen,fin,z,t:d.t,duracion:tiempo}
}
export function dejarGrano(d,antes,despues,dt,entrando){
 const h=d.hilo
 if(!h)return
 if(h.vuelo&&d.t>=h.vuelo.t+h.vuelo.duracion){
  d.trail.push(h.vuelo.fin);delete h.vuelo
 }
 if(!entrando||d.trail.length>=maxGrupos)return
 const avance=dist(antes,despues)
 if(avance<1e-8)return
 h.distancia=Math.min(pasoGrano+.025,h.distancia+avance)
 if(!h.vuelo&&h.distancia>=pasoGrano-1e-10){
  h.distancia=Math.max(0,h.distancia-pasoGrano)
  h.vuelo=desprender(d,despues,Math.min(1.32,avance/dt))
 }
}
export function actualizarPista(w){
 if(!w.data.hilo)return
 const {p,j}=pista(w.data)
 if(p)w.pos.grano=p
 else w.active=w.active.filter(k=>k!=='grano')
 w.indicio=j
}
export function pasoEntrada(d){
 return d.hilo?{trazo:llegada,pk:d.entry-d.hilo.resta}:{trazo:main,pk:d.entry}
}
export function registrarPaso(d,pk){
 if(d.hilo)d.hilo.resta=Math.max(0,-pk)
 d.entry=Math.max(0,pk)
}
