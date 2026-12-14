// Control geométrico del brazo de cámara en los dos soportales contiguos.
// Estima la cota libre antes del último barrido de muros y pilares.
import perfiles20 from '../mobiliario_sur24.json' with {type:'json'}
import perfiles19 from '../mobiliario_sur19.json' with {type:'json'}
import datos from './Techos.json' with {type:'json'}
const {cubiertas,tolerancia_m:seguro,borde_m:borde,paso_m:paso,caida_inv_m:caida,transicion_m:faja}=datos
// Soportal inmediato del 20, al final del vuelo del 19. Referencia 0757, lado de v[2] a v[1].
// Los apoyos se leen del mismo lote que se utiliza en el barrido de muros.
const paño20={id:20,origen:[72.55,-43.21],direccion:[-2.72,2.16].map(k=>k/Math.hypot(2.72,2.16)),
 bandas:[[.011,3.474,-.011,2.117,81.421],[.034,3.443,1.907,2.259,81.241],[.028,3.459,2.207,3.103,81.389]]}
// Balcones vecinos de las partes 0756 y 0753. Se comprueba también el primer tramo exterior al giro.
function paño(id,x,y,X,Y,z,profundidad){
 const dx=X-x,dy=Y-y,l=Math.hypot(dx,dy)
 return {id,origen:[x,y],direccion:[dx/l,dy/l],bandas:[[.016,l-.016,.061,profundidad,z]]}
}
const paño21=paño(21,71.43,-39.30,67.11,-35.94,81.709,1.254)
const paño22=paño(22,67.03,-35.89,63.22,-33.16,81.709,1.254)
const techos=[...cubiertas,paño20,paño21,paño22]
export function techoSur(p,eye,to,z){
 if(z<80.78||z<=eye||Math.max(p[0],to[0])<60||Math.min(p[0],to[0])>94||
    Math.max(p[1],to[1])< -55||Math.min(p[1],to[1])> -30)return z
 const dx=to[0]-p[0],dy=to[1]-p[1],n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/paso))
 let cota=z+faja
 for(const {origen:[X,Y],direccion:[a,b],bandas}of techos){
  const u=(p[0]-X)*a+(p[1]-Y)*b,v=(p[0]-X)*b-(p[1]-Y)*a
  const du=dx*a+dy*b,dv=dx*b-dy*a
  for(const [l,r,s,h,m]of bandas){
   if(m-seguro>=cota)continue
   const radio=borde+Math.sqrt((cota-m+seguro)/caida)
   if(Math.min(u,u+du)>r+radio||Math.max(u,u+du)<l-radio||
      Math.min(v,v+dv)>h+radio||Math.max(v,v+dv)<s-radio)continue
   // El ajuste se extingue de forma continua en los dos extremos y al salir a la plaza.
   for(let j=n;j>0;j--){
    const t=j/n,x=u+du*t,y=v+dv*t
    const ix=Math.max(l-x-borde,x-r-borde,0),iy=Math.max(s-y-borde,y-h-borde,0)
    const limite=m-seguro+caida*(ix*ix+iy*iy)
    if(limite<eye+(cota-eye)*t)cota=eye+(limite-eye)/t
   }
  }
 }
 if(cota>=z+faja)return z
 if(cota<=z-faja)return Math.max(eye,cota)
 return Math.max(eye,z-(z+faja-cota)**2/(4*faja))
}
// En 0756, el bajante y la carpintería llegan a sobresalir 219 y 212 mm respectivamente.
// Desde el centro óptico, la esquina del rectángulo de recorte de 32:9 dista 114,6 mm.
// Separar 10 cm las muestras y reservar círculos de 18 cm a 16,5 cm de la cara catastral.
const resaltes=[.117,...Array.from({length:18},(_,i)=>1.34+.096*i)].map(u=>{
 const {origen:[X,Y],direccion:[a,b]}=paño21
 return [X+a*u+b*.165,Y+b*u-a*.165]
})
function recorte(p,to){
 if(Math.max(p[0],to[0])<64||Math.min(p[0],to[0])>76||
    Math.max(p[1],to[1])< -43||Math.min(p[1],to[1])> -32)return 1
 const x=to[0]-p[0],y=to[1]-p[1],l=Math.hypot(x,y)
 if(l<.001)return 1
 let tope=l
 for(const [a,b]of resaltes){
   const u=a-p[0],v=b-p[1],d2=u*u+v*v
   if(d2>=(tope+.18)**2)continue
   const d=Math.sqrt(d2),s=(u*x+v*y)/l
   // La distancia lateral se prolonga por detrás del ojo sin saltar al pasar la perpendicular.
   const pasa=s<0?d-s:Math.abs(u*y-v*x)/l
   tope=Math.min(tope,Math.max(0,d-.18)+2.6*Math.max(0,pasa-.18))
 }
 return Math.max(.007,tope/l)
}
export function limitarTechoSur(p,eye,target,endY,fraction){
 if(fraction<=0)return null
 const dx=target[0]-p[0],dy=target[1]-p[1]
 const position=fraction===1?target:[p[0]+dx*fraction,p[1]+dy*fraction]
 const z=eye+(endY-eye)*fraction
 const tope=recorte(p,position)*fraction
 const nivel=techoSur(p,eye,position,z)
 if(nivel===z)return tope<fraction?{altura:endY,giro:0,tope}:null
 const horizontal=Math.hypot(dx,dy)*fraction
 const giro=Math.atan2(nivel-eye,horizontal)-Math.atan2(z-eye,horizontal)
 return {altura:eye+(nivel-eye)/fraction,giro,tope}
}

const ejes20=perfiles20.map(({puntos:q})=>[0,1].map(k=>q.reduce((s,p)=>s+p[k],0)/q.length))
const apoyos=[...datos.pilares,...ejes20].map(([x,y])=>[x,y,datos.radio_lente_y_pilar_m])
// En el 19, el paso al hombro sube 27 cm la lente. La línea previa a esa elevación puede pasar bajo
// los travesaños de la reja. Se reserva una distancia a sus caras delanteras también en planta.
const frentes19=perfiles19.filter(p=>p.elemento?.endsWith('travesaño 1')).map(p=>p.puntos.slice(2))
const frente20=[[72.55,-43.21],[69.83,-41.05],[71.43,-39.3],[67.11,-35.94]]
for(const line of [...datos.fachadas,...frentes19,frente20]){
 for(let k=1;k<line.length;k++){
  const [a,b]=line[k-1],dx=line[k][0]-a,dy=line[k][1]-b
  const n=Math.ceil(Math.hypot(dx,dy)/datos.paso_pared_m)
  for(let i=k===1?0:1;i<=n;i++)apoyos.push([a+dx*i/n,b+dy*i/n,datos.radio_pared_m])
 }
}
export function enGaleria(p){
 const x=p[0]-87.34,y=p[1]+50.84
 if(x>6||x< -24||y< -3||y>19)return 0
 const a=-.89996071,b=.435971,u=x*a+y*b,v=x*b-y*a
 const d=Math.max(0,-.7-u,u-20.38,-.475-v,v-5.25)
 const t=Math.max(0,1-d/1.82)
 return t*t*(3-2*t)
}
// Al rozar un apoyo o una fachada la distancia libre llega a variar varios metros en un giro de tres grados.
// Reservar ángulo para la retirada a ambos lados de cada obstáculo, sin modificar las huellas de paso.
export function anticiparPilares(p,to){
 const x=to[0]-p[0],y=to[1]-p[1],l=Math.hypot(x,y)
 if(l<.001)return 1
 let tope=l
 for(const [a,b,r]of apoyos){
  const u=a-p[0],v=b-p[1],d2=u*u+v*v
  if(d2>=(tope+r)*(tope+r))continue
  const d=Math.sqrt(d2),s=x*u+y*v
  const libre=Math.max(0,d-r)
  // Modera el tramo de cámara al pasar pegado a un apoyo, aun con el pilar a la espalda.
  if(r===datos.radio_lente_y_pilar_m)tope=Math.min(tope,0.51+3.08*libre+0.38*Math.max(0,-s/l))
  if(s<0&&d>2*r)continue
  const angulo=Math.atan2(Math.abs(x*v-y*u),s)
  const sombra=Math.asin(Math.min(1,r/d))
  const exterior=Math.max(0,angulo-sombra)
  // Entre el eje y el borde de la silueta se recupera parte de la distancia de tangencia.
  // El barrido contra la planta real sigue teniendo prioridad en cualquier dirección.
  const tangente=Math.sqrt(Math.max(0,d2-r*r))
  // El margen frente a la reja del 19 se mantiene completo al pegarse a la pared.
  const visibilidad=r===datos.radio_lente_y_pilar_m?1:Math.min(1,Math.max(0,(libre-.15)/.18))
  const origen=libre+visibilidad*Math.max(0,tangente-libre)*Math.min(1,(angulo/sombra)**2)
  // Cerca del cuerpo un pequeño desplazamiento cambia a la vez la altura y la mirada.
  const cerca=Math.min(exterior,Math.max(0,1.43-origen)/2.24)
  tope=Math.min(tope,origen+2.24*cerca+datos.retirada_m_por_radian*(exterior-cerca))
 }
 return Math.max(.007,tope/l)
}
