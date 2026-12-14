// Reanudación de los guardados anteriores al apoyo exterior del pórtico.
// La bolsa posterior no añade geometría ni abre un paso junto al ábside.
import reserva from '../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Reserva_estudio.json' with {type:'json'}
import sitios from '../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Sitios_levante.json' with {type:'json'}
import contornos from './contornos.json' with {type:'json'}
import C from './control.json' with {type:'json'}
import {dist,closest} from './geo.js'
import {cuello,despeje} from './contactoMula.js'
import {salvarGiro} from './rescate.js'
import {salvarPretil} from './recuperarPretil.js'

const activo=contornos.some(c=>c.id==='Levante')
const margen=.0005,radios=[C.radioElvira-margen,C.radioMula-margen]
const [x0,y0,x1,y1]=reserva.limites
const cerca=([x,y],r=0)=>x>=x0-r&&x<=x1+r&&y>=y0-r&&y<=y1+r
function dentro(p,v){
 let si=false
 for(let i=0,j=v.length-1;i<v.length;j=i++){
  const a=v[j],b=v[i]
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])si=!si
 }
 return si
}
function anillo(v){
 return {v,x0:Math.min(...v.map(q=>q[0])),x1:Math.max(...v.map(q=>q[0])),y0:Math.min(...v.map(q=>q[1])),y1:Math.max(...v.map(q=>q[1]))}
}
const frente=[anillo(reserva.frente_xy)]
const previos=sitios.previos.map(anillo)
const muros=[...frente,...previos]
const lado=([x,y],[u,v],[s,t])=>(u-x)*(t-y)-(v-y)*(s-x)
function toca(a,b,r,lista){
 const ax=Math.min(a[0],b[0])-r,bx=Math.max(a[0],b[0])+r,ay=Math.min(a[1],b[1])-r,by=Math.max(a[1],b[1])+r
 for(const z of lista){
  if(z.x1<ax||z.x0>bx||z.y1<ay||z.y0>by)continue
  const v=z.v
  if(dentro(a,v)||dentro(b,v))return true
  for(let i=0,j=v.length-1;i<v.length;j=i++){
   const c=v[j],d=v[i]
   if(Math.max(c[0],d[0])<ax||Math.min(c[0],d[0])>bx||Math.max(c[1],d[1])<ay||Math.min(c[1],d[1])>by)continue
   if(lado(a,b,c)*lado(a,b,d)<0&&lado(c,d,a)*lado(c,d,b)<0)return true
   if(dist(a,closest(a,c,d))<r||dist(b,closest(b,c,d))<r||dist(c,closest(c,a,b))<r||dist(d,closest(d,a,b))<r)return true
  }
 }
 return false
}
export function enLevante(p,r=0){
 return activo&&cerca(p,r)&&(dentro(p,reserva.reserva_xy)||toca(p,p,r,frente))
}
function roce(v,lista){
 return [v,v[3].grupa,v[3].flanco].some(([a,r,,u])=>toca(a,u.extremo,r-margen,lista))
}
export function estorbaLevante(d){
 if(!activo||!cerca(d.p,4)&&!cerca(d.m,4))return false
 return enLevante(d.p,radios[0])||enLevante(d.m,radios[1])||
  (cerca(d.m,2)&&roce(cuello(d.m,d.ma),frente))||
  (!!d.s.ramal&&toca(d.p,d.m,.06,frente))
}
function opciones(p,k){
 const puntos=k?sitios.m:sitios.p
 return puntos.map(q=>({q,coste:Math.round(1e6*((p[0]-q[0])**2+(p[1]-q[1])**2))})).sort((a,b)=>a.coste-b.coste)
}
export function salvarLevante(d,revisar=p=>p){
 if(!d.lab||!estorbaLevante(d))return false
 // En un plano anterior los dos centros podían quedar incompatibles a la vez.
 // Resolver primero el otro lugar con su propio criterio de lado de calle.
 // La devolución de identidad preserva la posición del pórtico para este ajuste.
 if(!d.s.ramal&&dist(d.p,d.m)>8){
  const rastro=d.trail
  salvarGiro(d,p=>p)||salvarPretil(d,p=>p)
  if(d.hilo)d.trail=rastro
 }
 const juntos=!!d.s.ramal,ant=[d.p,d.m]
 const cambia=ant.map((p,k)=>enLevante(p,radios[k]))
 const lista=ant.map((p,k)=>cambia[k]?opciones(p,k):[{q:revisar(p,radios[k],!!k),coste:0,ok:true}])
 function viable(c,k){
  return c.ok??(c.ok=!toca(ant[k],c.q,.045,previos))
 }
 function orientar(p,m){
  if(!juntos&&!cerca(m,5)&&dist(p,m)>3)return d.ma
  const ang=juntos?Math.atan2(p[0]-m[0],p[1]-m[1]):d.ma
  const paso=Math.PI/16
  for(let i=0;i<=(juntos?4:16);i++)for(const signo of (i?[1,-1]:[1])){
   const ma=ang+signo*i*paso
   const v=cuello(m,ma)
   if(despeje(p,v)>=-margen&&!roce(v,muros))return ma
  }
 }
 function buscar(){
  let mejor=Infinity,solucion
  for(const a of lista[0]){
   if(a.coste>=mejor)break
   if(!viable(a,0))continue
   for(const b of lista[1]){
    const coste=a.coste+b.coste
    if(coste>=mejor)break
    const l=dist(a.q,b.q)
    // Tolerancia de 1 nm al pasar de metros a centímetros en los guardados.
    if(l<(juntos?1.84:C.radioElvira+C.radioMula)-1e-9||juntos&&l>3.10+1e-9||!viable(b,1))continue
    if(juntos&&toca(a.q,b.q,.10,muros))continue
    const ma=orientar(a.q,b.q)
    if(ma===undefined)continue
    mejor=coste;solucion=[a.q.slice(),b.q.slice(),ma]
    break
   }
  }
  return solucion
 }
 let salida=buscar()
 if(!salida){
  const par=juntos||dist(d.p,d.m)<=4.
  // Conservar al otro actor si es posible. Solo si el par queda bloqueado se
  // ensayan dos apoyos en el mismo espacio exterior, sin cruzar muros previos.
  // Un hocico en el nuevo frente puede requerir apartar a una mula suelta
  // cuyo centro estaba libre. La arriera distante conserva su posición.
  for(let k=0;k<2;k++)if(!cambia[k]&&(par||k===1&&cerca(d.m,2)))lista[k].push(...opciones(ant[k],k))
  salida=buscar()
 }
 if(!salida)throw Error('La posición guardada junto al pórtico de El Salvador requiere revisión.')
 ;[d.p,d.m,d.ma]=salida
 if(!d.hilo)d.trail=[]
 delete d.impulso
 return true
}
