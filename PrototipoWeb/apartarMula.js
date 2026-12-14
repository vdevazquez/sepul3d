// Buscar sitio para trabajar sin mover la calle, el carro, el puesto ni la fila.
// Las cuatro cápsulas de la recua se miden en el suelo de cada apoyo. Cuando
// se parte de un roce se permite salir de él, nunca avanzar dentro del objeto.
import {clear,closest,dist,lerp,nearObstacle,onStairs,places,wallTramo} from './geo.js'
import {cuello,despeje} from './contactoMula.js'
import {offset,bearing,C} from './motor.js'

const {cos,sin,abs,min,max,ceil,PI}=Math

function recorrido(w,carga){
 const {m,p,ma,lab,s}=w.data
 const limite=carga?places.corral:w.pos.ines
 const piezas=w.solid.filter(b=>dist(b[0],m)<5.4)
 const perfil=q=>{
  const v=cuello(q,ma),l=[v,v[3].grupa,v[3].flanco,[q,C.radioMula,1.65,{extremo:q}]]
  return {v,l}
 }
 const separacion=(tramo,id)=>{
  const [a,r,,{extremo:b}]=tramo
  if(!id)return (wallTramo(a,b,r+.075,lab)?.d??r+.075)-r
  const p=closest(id[0],a,b)
  if(!id[3])return dist(id[0],p)-id[1]-r
  let d=.05
  for(let i=0;i<6;i++){
   const h=nearObstacle(lerp(a,b,i/5),id,r+.06)
   if(h)d=min(d,h.d-h.reach+.06)
  }
  return d
 }
 const inicio=perfil(m)
 const medidas=[null,...piezas].map(id=>[id,min(.016,...inicio.l.map(tramo=>separacion(tramo,id)))])
 const alPaso=min(.02,despeje(p,inicio.v))
 const toca=onStairs
 return (q,n)=>{
  if(dist(q,limite)>=(s.auxilio?5.975:4.39)||!clear(q,limite,s.auxilio?.24:.09,lab))return false
  if(s.ramal&&(dist(q,p)>3.15||!clear(q,p,.06,lab)))return false
  // Barrer el disco sin saltarse un vértice entre dos muestras.
  // El índice de tramos admite segmentos de hasta 1,4 m.
  const medio=lerp(m,q,.5)
  if(wallTramo(m,medio,C.radioMula,lab)||wallTramo(medio,q,C.radioMula,lab))return false
  for(let i=n;i>=1;i--){
   const o=lerp(m,q,i/n),{v,l}=perfil(o)
   if(toca(o)||despeje(p,v)<(i===n?.008:alPaso-.002))return false
   for(const [id,margen] of medidas){
    if(id&&dist(id[0],o)>(id[3]?.l||0)+id[1]+2.07)continue
    for(const tramo of l)if(separacion(tramo,id)<(i===n?0:margen-.002))return false
   }
  }
  return true
 }
}

// El sentido de la cabeza no cambia. Un paso al costado o hacia atrás deja
// libre la cara sur por la que se alza la carga. También cuenta la cuerda.
export function apartarMula(w,carga,lado,buscar){
 const {m,ma}=w.data
 const origen=carga?places.corral:places.puesto
 const objetivo=carga?[origen[0]-lado*.253,origen[1]-1]:[origen[0]-lado*1.14,origen[1]+.09]
 const radial=bearing(origen,m),alejar=bearing(objetivo,m)
 let pasa
 const opciones=[]
 for(const largo of [.41,.82,1.23,1.64]){
  for(const a of [radial,alejar,ma+PI,ma+PI*.5,ma-PI*.5,radial+.453,radial-.453,alejar+.38,alejar-.38,ma,radial+1.02,radial-1.02]){
    const q=offset(m,a,largo)
    const distancia=dist(origen,q),poste=dist(objetivo,q)
    if(distancia<(carga?2.45:1.75)||poste<(carga?1.69:1.54))continue
    const costo=largo+.06*abs(sin(a-ma))-.08*min(2.6,poste)-.04*min(2.69,distancia)
    opciones.push({q,largo,costo})
  }
 }
 opciones.sort((a,b)=>a.costo-b.costo)
 for(const {q,largo} of opciones){
  if(!(pasa??=recorrido(w,carga))(q,ceil(largo/.065)))continue
  const ajuste=buscar(q)
  if(!ajuste)continue
  const x=q[0]-m[0],y=q[1]-m[1],trancos=ceil(largo/.42)
  return {destino:q,x:x*cos(ma)-y*sin(ma),z:-x*sin(ma)-y*cos(ma),duracion:.87*trancos,trancos,ajuste}
 }
}
