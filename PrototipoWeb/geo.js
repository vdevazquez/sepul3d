import {bordes as pasosElevados,superficiePaso,nave} from './pasarelas.js'
import {pasoRetranqueado,peldaño} from './parches.js'
import {cortes} from './niveles.js'
import {alturaVilla} from './region.js'
import contornos from './contornos.json' with {type:'json'}
import recinto from '../Arte/Subida/Frentes/Bordes/Recinto.json' with {type:'json'}
import bancos from '../Arte/Referencias/mobiliario_trigo.json' with {type:'json'}
import roturas from '../Arte/Precision/Barbacana/roturas.json' with {type:'json'}
// Coordenadas de simulación [E-437250, N-4572050]. Nunca convertir en grados.
import nuevaCota from '../Arte/Nube/suelo2025.json' with {type:'json'}
import {usarNube,bordeZ} from './borde.js'
export {usarNube}
export const extendida=usarNube&&!(typeof location!=='undefined'&&new URLSearchParams(location.search).has('entorno05'))
import extra from '../Arte/Referencias/mobiliario_museo.json' with {type:'json'}
import dem from '../BaseOriginal/Base_Sepulveda/MDT05.json' with {type:'json'}
import roads from '../BaseOriginal/Base_Sepulveda/Calles_OSM.json' with {type:'json'}
import parts from '../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json' with {type:'json'}
import heights from '../Arte/Geometria/volumenes.json' with {type:'json'}
import feet from '../Arte/Geometria/azogue_pies.json' with {type:'json'}
import gate from '../Arte/Geometria/azogue_tri.json' with {type:'json'}
import places from './lugares.json' with {type:'json'}
import cotas from './cotasVuelo.json' with {type:'json'}
import elements from '../Arte/Geometria/objetos_pnoa.json' with {type:'json'}
export {parts,heights,feet,gate,roads,places,dem}
export const clamp=(a,b,c)=>Math.min(c,Math.max(a,b)), dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]), lerp=(a,b,f)=>[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f]
export function height(p) {
 const [x,y]=p
 if(!usarNube||x< -152.5||x>152.5||y< -152.5||y>152.5)return extendida?alturaVilla(x,y):original(p)
 const patch=bordeZ(x,y)
 if(patch!==undefined)return patch
 return cuadricula([x,y])
}
export function cuadricula([x,y]){
 const j=2*(152.5+x),i=2*(152.5-y),a=Math.min(i|0,609),b=Math.min(j|0,609),v=j-b,u=i-a
 const t=nuevaCota[a],r=nuevaCota[a+1]
 if(u+v<=1)return t[b]*(1-u-v)+r[b]*u+t[b+1]*v
 return r[b+1]*(u+v-1)+r[b]*(1-v)+t[b+1]*(1-u)
}
export function original([x,y]) {
 const j=clamp((747.5+x)/5,0,298.999999),i=clamp((747.5-y)/5,0,298.999999)
 const a=i|0,b=j|0,u=i-a,v=j-b
 return (1-u)*((1-v)*dem[a][b]+v*dem[a][b+1])+u*((1-v)*dem[a+1][b]+v*dem[a+1][b+1])-900
}
const r=Object.fromEntries(roads.map(a=>[a[5],a[2]]))
export const trigo=r[292739224], plaza=r[32451203], barbacana=r[32451172], santos=r[31729919].slice(0,6), cuesta=[...r[292662915]].reverse()
export const ruta=[...trigo,...plaza.slice(1),...barbacana.slice(1),...santos.slice(1)]
export const conde=[...r[35913295].slice(-6).reverse(),[-5.27,-32.15],...r[292662908].slice(0,7).reverse()]
export function path(points){
 const s=[0]
 for(let i=1;i<points.length;i++)s[i]=s[i-1]+dist(points[i-1],points[i])
 const length=s.at(-1)
 function at(m){
   if(m<=0)return points[0].slice()
   if(m>=length)return points.at(-1).slice()
   const i=s.findIndex(t=>t>=m)
   return lerp(points[i-1],points[i],(m-s[i-1])/(s[i]-s[i-1]))
 }
 function near(p){
   let d=Infinity,m=0,q
   for(let i=1;i<points.length;i++){
    const c=closest(p,points[i-1],points[i]),t=dist(p,c)
    if(t<d){d=t;m=s[i-1]+dist(c,points[i-1]);q=c}
   }
   return {d,m,q}
 }
 return {length,points,s,at,near}
}
export const main=path(ruta), hill=path(cuesta), access=path(conde)
// En el laboratorio la trayectoria cruza las dos bocas que sugiere la foto de 2025.
// Es una maniobra dentro de la calle. El eje de referencia permanece íntegro.
export const arranqueSubida=Object.freeze([21.21,1.8867])
export const portico=[feet[0][3],feet[1][4],feet[1][3],feet[0][0]]
export const centros=[lerp(portico[0],portico[1],.5),lerp(portico[2],portico[3],.5)]
const marca=ruta.indexOf(santos[2])
if(marca<1)throw Error('Falta el segmento de control de los Santos Justo y Pastor')
export const pasoLab=path([...ruta.slice(0,marca),...centros,...ruta.slice(marca+1)])
export const ejePaso=path([santos[1],...centros,santos[3]])
export const techoPaso=80.48
export function bajoArco(p){
 if(Math.abs(p[0])>4.35||Math.abs(p[1]-74.6)>2.35)return false
 return dentro(p,portico)||portico.some((a,i)=>dist(closest(p,a,portico[(i+1)%4]),p)<.18)
}
export function area(p){
 let d=Infinity,title='Sepúlveda'
 for(const [name,type,pts,b,t] of roads){
   if(b||t||!name)continue
   for(let i=1;i<pts.length;i++){
    let q=dist(p,closest(p,pts[i-1],pts[i]))
    if(q<d){d=q;title=name}
   }
 }
 return dist(p,[0.33,75.5])<6?'Puerta del Azogue':d>24?'Sepúlveda':title
}
export function closest([x,y],a,b){
 const u=b[0]-a[0],v=b[1]-a[1],t=clamp(((x-a[0])*u+(y-a[1])*v)/(u*u+v*v||1),0,1)
 return [a[0]+u*t,a[1]+v*t]
}
const cells=new Map(),cell=([x,y])=>Math.floor(x/8)*1000+Math.floor(y/8)
function add(poly,id,mode=0,top=Infinity,bottom=-Infinity,niveles=false){
 for(let i=0;i<poly.length;i++){
   const a=poly[i],b=poly[(i+1)%poly.length],edge={a,b,id,mode,top,bottom,niveles,
     x0:Math.min(a[0],b[0]),x1:Math.max(a[0],b[0]),y0:Math.min(a[1],b[1]),y1:Math.max(a[1],b[1])}
  if(!dist(a,b))continue
  for(let x=Math.floor((Math.min(a[0],b[0])-2)/8);x<=Math.floor((Math.max(a[0],b[0])+2)/8);x++)
   for(let y=Math.floor((Math.min(a[1],b[1])-2)/8);y<=Math.floor((Math.max(a[1],b[1])+2)/8);y++){
    const k=x*1000+y
    if(!cells.has(k))cells.set(k,[])
    cells.get(k).push(edge)
   }
 }
}
// El retranqueo de la puerta cambia únicamente el contacto a la altura de los pies.
// Se conservan la huella DGC, el contorno en el mapa y las cubiertas originales.
const retranqueos=new Map([pasoRetranqueado,nave].map(p=>[p.id,p.limite]))
parts.forEach(([,rings],i)=>rings.forEach((poly,j)=>add(extendida&&j===0?(retranqueos.get(i)??poly):poly,i,i===591?-1:0)))
extra.forEach(poly=>add(poly,586,1))
bancos.forEach(({puntos,alto})=>add(puntos,551,1,height(puntos[0])+alto))
contornos.forEach(({puntos,alto,id,Zsuperior,Zinferior})=>add(puntos,id,1,Zsuperior??height(puntos[0])+alto,Zinferior))
feet.forEach(poly=>add(poly,591,1))
const dentro=(p,poly)=>{
 let inside=false
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
   const a=poly[i],b=poly[j]
   if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside
 }
 return inside
}
export const equipamiento=[...extra,...[...bancos,...contornos].filter(e=>e.Zinferior==null||e.Zinferior<height(e.puntos[0])+1.84).map(e=>e.puntos)]
const roza=(p,v,radio)=>dentro(p,v)||v.some((a,i)=>dist(p,closest(p,a,v[(i+1)%v.length]))<radio)
const hayCierre=contornos.some(d=>d.id==='Cierre')
export const tapia=recinto.frente_exterior
export function enCierre(p,r=0){
 if(!hayCierre||p[0]<-38-r||p[0]>-15+r||p[1]<20-r||p[1]>28+r)return false
 return dentro(p,recinto.bolsa_segregada)||roza(p,recinto.cierre_bruto,r)
}
// La máscara de sombra aproxima apoyos por el primer vértice. Para una
// partida en pendiente cuenta el suelo bajo el actor, igual que al andar.
const apoyos=[...extra.map(puntos=>({puntos})),...bancos,...contornos].map(({puntos,Zinferior})=>({
 puntos,Zinferior,
 x0:Math.min(...puntos.map(q=>q[0])),x1:Math.max(...puntos.map(q=>q[0])),
 y0:Math.min(...puntos.map(q=>q[1])),y1:Math.max(...puntos.map(q=>q[1]))
}))
export const invadido=(p,r)=>enCierre(p,r)||apoyos.some(a=>p[0]>=a.x0-r&&p[0]<=a.x1+r&&p[1]>=a.y0-r&&p[1]<=a.y1+r
 &&(a.Zinferior==null||height(p)+1.84>=a.Zinferior)&&roza(p,a.puntos,r))
// Evita que la cápsula atraviese o escale la cara casi vertical.
// Restricción bidireccional del talud, sin cerrar el eje de la calzada.
if(extendida)pasosElevados((par,id,superior,inferior)=>add(par,id,0,superior,inferior,true))
if(extendida)for(const par of cortes)add(par,'SanBartolome')
if(usarNube){
 const lines=roturas.secciones.filter(p=>p.integrar).map(p=>p.pie)
 for(let i=1;i<lines.length;i++)add([lines[i-1].slice(0,2),lines[i].slice(0,2)],'frente')
}
export const stairs=roads.filter(a=>a[1]==='steps').map(a=>path(a[2]))
export const onStairs=p=>stairs.some(line=>line.near(p).d<1.12)
export function wall(p,radio=.3,lab=false,z=-Infinity,pisada=null){
 let best=radio,hit=null,cota
 for(const e of cells.get(cell(p))||[]){
   // Una celda llega a reunir decenas de secciones cortas de un mismo murete.
   // Descartar por caja sin reordenar empates ni tocar sus extremos o alturas.
   const margen=best+1e-8
   if(e.x0>p[0]+margen||e.x1<p[0]-margen||e.y0>p[1]+margen||e.y1<p[1]-margen)continue
   if(z>e.top+.13)continue
   if(e.niveles&&z===-Infinity){
      const h=pisada?.z??height(p)
      if(h>e.top+.12||h+1.84<e.bottom)continue
   }
   if(e.mode&&(lab?e.mode<0:e.mode>0))continue
   if(!(e.niveles&&z===-Infinity)&&e.bottom!==-Infinity&&(z===-Infinity?(cota??=height(p)+1.84):z+.19)<e.bottom)continue
   const c=closest(p,e.a,e.b),d=dist(c,p)
   if(d<best){best=d;hit={d,c,id:e.id}}
 }
 return hit
}
// Distancia del eje de la testera al tramo de pared más cercano, acotada
// por "maximo". Envolvente corta en planta y margen de 2 m en el índice.
// El extremo libre puede girar sobre una esquina aunque el centro no se mueva.
export function wallTramo(a,b,maximo=.85,lab=true){
 const x=a[0],y=a[1],u=b[0]-x,v=b[1]-y,h=u*u+v*v
 if(h>1.96||maximo>1.25||maximo<0)throw RangeError('Envolvente fuera del índice de testera')
 const m=[x+.5*u,y+.5*v]
 let mejor=maximo*maximo,id=null,cx,cy
 function separar(px,py,dx,dy,x0,y0,z,clave,sobrePared){
  const ex=px-x0,ey=py-y0,t=clamp((ex*dx+ey*dy)/(z||1),0,1)
  const rx=ex-t*dx,ry=ey-t*dy
  const d=rx*rx+ry*ry
  if(d<mejor){
   mejor=d;id=clave;cx=sobrePared?px:x0+dx*t;cy=sobrePared?py:y0+dy*t
  }
 }
 for(const e of cells.get(cell(m))||[]){
  if(e.mode&&(lab?e.mode<0:e.mode>0))continue
  const c=e.a,d=e.b
  if(Math.max(c[0],d[0])+maximo<Math.min(x,b[0])||Math.min(c[0],d[0])-maximo>Math.max(x,b[0])||
     Math.max(c[1],d[1])+maximo<Math.min(y,b[1])||Math.min(c[1],d[1])-maximo>Math.max(y,b[1]))continue
  if(e.bottom!==-Infinity&&Math.max(height(a),height(b))+1.84<e.bottom)continue
  const i=d[0]-c[0],j=d[1]-c[1],l=i*i+j*j,k=u*j-v*i
  const ex=c[0]-x,ey=c[1]-y
  if(k!==0){
   const s=(ex*j-ey*i)/k,t=(ex*v-ey*u)/k
   if(s>=0&&s<=1&&t>=0&&t<=1)return {d:0,c:[x+s*u,y+s*v],id:e.id}
  }
  separar(c[0],c[1],u,v,x,y,h,e.id,true)
  separar(d[0],d[1],u,v,x,y,h,e.id,true)
  separar(x,y,i,j,c[0],c[1],l,e.id,false)
  separar(b[0],b[1],i,j,c[0],c[1],l,e.id,false)
 }
 return id===null?null:{d:Math.sqrt(mejor),id,c:[cx,cy]}
}
export function clear(a,b,r,lab){
 const n=Math.ceil(dist(a,b)/Math.min(.18,r))
 for(let i=1;i<=n;i++)if(wall(lerp(a,b,i/n),r,lab))return false
 return true
}
// Las coordenadas de cada elemento se leen en planta. Las copas no son obstáculos sólidos.
export function fixedObstacles(cars,trees){
 const result=[]
 for(const {id,tipo,x,y,azimut,largo,ancho,conflicto} of elements){
  if(conflicto)continue
  const u=azimut*Math.PI/180
  if(tipo==='copa'&&trees)result.push([[x,y],.195,cotas[id]?.alto??Math.min(largo*.77,6.6)])
  if(tipo==='vehiculo'&&cars)result.push([[x,y],ancho*.5,cotas[id]?.alto??1.32,{a:Math.sin(u),b:Math.cos(u),l:largo*.5}])
 }
 return result
}
export function nearObstacle(p,[o,r,h,box],radius){
 if(box?.extremo){
  const c=closest(p,o,box.extremo),d=dist(p,c)
  return d<radius+r?{d,c,reach:radius+r}:null
 }
 const x=p[0]-o[0],y=p[1]-o[1]
 const bound=radius+(box?box.l+r:r)
 if(Math.abs(x)>bound||Math.abs(y)>bound)return null
 if(!box){
  const d=Math.hypot(x,y)
  return d<radius+r?{d,c:o,reach:r+radius}:null
 }
 const {a,b,l}=box,u=x*a+y*b,v=x*b-y*a
 const dx=clamp(u,-l,l),dy=clamp(v,-r,r),d=Math.hypot(u-dx,v-dy)
 return d<radius?{d,c:[o[0]+dx*a+dy*b,o[1]+dx*b-dy*a],reach:radius}:null
}
// Contacto continuo por subpasos. Se mantienen las coordenadas de los muros.
export function move(a,b,r,lab,obstacles=[],animal=false,nivel=null){
 const n=Math.max(1,Math.ceil(dist(a,b)/.09)),dx=(b[0]-a[0])/n,dy=(b[1]-a[1])/n
 let p=a
 for(let i=0;i<n;i++){
   let c=[p[0]+dx,p[1]+dy]
   for(let j=0;j<4;j++){
    let h=wall(c,r,lab,-Infinity,nivel)
    let reach=r
    if(!h)for(const item of obstacles){
     const collision=nearObstacle(c,item,r)
     if(collision){h=collision;reach=h.reach;break}
    }
    if(!h||h.d<1e-8)break
    c=lerp(h.c,c,(reach+.0001)/h.d)
   }
   const largo=dist(p,c)
   if(Math.max(...c.map(Math.abs))>746||largo>.18)break
   const previo=nivel?.z??height(p),suelo=height(c)
   const apoyo=nivel&&superficiePaso(c,previo,suelo)
   const h=apoyo?.z??suelo
   const dz=Math.abs(previo-h)
   if(dz>Math.max(.09,largo*1.15)&&!(extendida&&lab&&!animal&&peldaño(p,c,dz)))break
   if(wall(c,r-.0005,lab,-Infinity,apoyo)||animal&&onStairs(c)||obstacles.some(item=>nearObstacle(c,item,r-.0005)))break
   p=c
   if(nivel){nivel.z=h;nivel.id=apoyo?.id??null}
 }
 return p
}
export function cameraRay(p,eye,target,endY,lab,obstacles=[],afinar=false){
 const n=Math.ceil(dist(p,target)/.07)
 const choca=t=>{
  const c=lerp(p,target,t),y=eye+(endY-eye)*t
  return wall(c,.19,lab,y)||y<height(c)+.2||lab&&y>techoPaso-.14&&bajoArco(c)||obstacles.some(item=>nearObstacle(c,item,.13)&&y<height(item[0])+item[2]+.12)
 }
 for(let i=1;i<=n;i++)if(choca(i/n)){
  let tope=i/n,libre=(i-1)/n
  if(afinar){
   for(let j=0;j<5;j++){
    const m=.5*(tope+libre)
    if(choca(m))tope=m
    else libre=m
   }
   // Guardar medio paso de seguridad sin los saltos de 7 cm del barrido.
   libre-=.5/n
  }
  return Math.max(.02,libre)
 }
 return 1
}
