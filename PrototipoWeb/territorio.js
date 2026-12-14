import {puestos,rotulo} from './pasarelas.js'
import campo from '../Arte/Villa/LaPena/Rotulo.json' with {type:'json'}
import alzados from '../Arte/Villa/Exterior/Alzados.json' with {type:'json'}
import {ampliacion} from './region.js'
// La visita se limita a la cartografía ya cargada por el juego.
// No hay World, reloj de misión, personajes, guardados ni teleportación de la partida.
import {parts,heights,height,extendida,area,move,wall,fixedObstacles,nearObstacle,dist,roads,main,hill,arranqueSubida,closest,clamp} from './geo.js'
import {fichas,codigo,cerca} from './tramos.js'
import {geografica} from './direccion.js'
import cubiertas from '../Arte/Villa/Casco/partes.json' with {type:'json'}
import referencias from '../BaseOriginal/Base_Sepulveda/Hitos_OSM.json' with {type:'json'}
const d=Math.PI/180
const h=n=>[referencias[n][1],referencias[n][2]]
// El rumbo se mide desde el norte de cuadrícula, en el sentido de las agujas del reloj.
// Los encuadres son decisiones de presentación. Los centros provienen de los hitos o del eje.
export const sitios=[
 ['Casco histórico',[10,20],316,50,-23, [13.25,-45.59],.84,.045],
 ['Villa completa',[0,0],1710,90,0],
 ['Plaza del Trigo',h(8),73,46,-46,[13.25,-45.59],.84,.045],
 ['Plaza de España',h(2),117,45,-67,main.at(49),1.79,.037],
 ['Barbacana',main.at(97),111,47,-35,main.at(86),-.71,.045],
 ['Puerta del Azogue',h(11),68,42,-46,main.at(158),-1.11,.162],
 // El hito del museo en el recorte OSM cae en 0590. La nave ocupa 0586.
 // Se toma el objetivo planimétrico y la estación de referencia C25.
 ['Museo de los Fueros',[-16.047964,119.585767],85,42,-32,[-20.02,100.209999],.202,.22],
 ['Subida El Salvador',hill.at(48),138,48,-32,arranqueSubida,-1.145,.17],
 ['Iglesia de El Salvador',h(5),133,42,-44,hill.at(hill.length-3),-1.04,.245],
 ['Castillo y Reloj',h(10),83,36,-55,[77.008644,-17.507923],-1.534,.258],
 ['La Peña',h(4),91,39,-16,[-99.31977,476.5799],.38225,.168],
 ['Mirador de la Peña',h(1),310,51,-28],
 ['Plaza de Santiago',h(6),94,48,-22,[-80.349998,-63.127186],.027,.192],
 ['Plaza de las Siete Llaves',h(3),157,48,38],
 ['San Bartolomé · Figón',[278.14,-47.54],55,37,138,[254.96,-37.924],2.273,.329],
 ['Torre de La Peña',[-74.98088,524.89501],71,35,131,[-101.90408,540.89435],2.09444,.36],
 ['Campo de la Virgen · Escalera',[-73.73772,500.86583],43,38,-62,[-67.61563,500.09847],-1.4461,.026],
 ['Campo de la Virgen · Rampa',[-72.30336,495.786],40,42,146,[-71.77510,500.19352],-3.01690,.011],
 ['Plaza del Castrón',[-83.73,552.37],61,43,9,[-85.33,534.01],.098,.131],
 ['Castrón · Portales 1 y 3',[-91.7,556.7],41,46,-59,[-86.327984,534.579453],-.645970,.18758],
 ['Castrón · Portales 2 y 4',[-74.36,554.07],41,46,54,[-90.229301,535.420802],.940424,.15776],
 ...puestos
]
export const enPlano=(p,r)=> {
 let si=false
 for(let j=r.length-1,k=0;k<r.length;j=k++){
  const [x,y]=r[k],[a,b]=r[j]
  if((y>p[1])!==(b>p[1])&&p[0]<(a-x)*(p[1]-y)/(b-y)+x)si=!si
 }
 return si
}
export function zonaVisita(p,nivel){
 const calle=rotulo(p,nivel)
 if(calle)return calle
 if(p[1]>445&&p[1]<514&&p[0]>-120&&p[0]<-63&&enPlano(p,campo.limite))return campo.nombre
 if(p[1]>532&&p[1]<574&&p[0]>-96&&p[0]<-70&&enPlano(p,[[-94.44,533.63],[-89.68,573.41],[-72.38,570.76],[-76.96,531.45]]))return 'Plaza del Castrón'
 return area(p)
}
export function cartografia(){
 const lista=fichas(),porParte=parts.map(()=>[]),techos=new Set(extendida?[...cubiertas,...ampliacion.keys()]:cubiertas)
 const extra=new Map(alzados.flatMap(a=>a.partes.map(i=>[i,a])))
 const avances=new Set(alzados.flatMap(a=>a.aproximados))
 for(const i of extra.keys())techos.add(i)
 for(const f of lista){
    if(avances.has(f.id)&&f.estado===0)f.estado=1
    porParte[f.parte].push(f)
 }
 const bloques=parts.map(([plantas,anillos],id)=>{
  const a=anillos[0],x=a.map(p=>p[0]),y=a.map(p=>p[1]),fs=porParte[id]
  const conFrente=fs.filter(f=>f.estado===1),verificados=fs.filter(f=>f.estado===2)
  const estado=verificados.length?3:conFrente.length?2:techos.has(id)?1:0
  return {id,estado,parte:'Parte_'+codigo(id),cima:extra.get(id)?.cimas?.[id]??extra.get(id)?.cima,plantas,anillos,fs,conFrente,verificados,
   min:[Math.min(...x),Math.min(...y)],max:[Math.max(...x),Math.max(...y)]}
 })
 const dentro=(p,b)=>p[0]>=b.min[0]&&p[0]<=b.max[0]&&p[1]>=b.min[1]&&p[1]<=b.max[1]&&enPlano(p,b.anillos[0])&&!b.anillos.slice(1).some(r=>enPlano(p,r))
 const buscarParte=p=>bloques.find(b=>dentro(p,b))
 const resumen={partes:bloques.length,caras:lista.length,cubiertas:techos.size,
   porEstado:[0,1,2,3].map(e=>bloques.filter(b=>b.estado===e).length),
   frentes:[0,1,2].map(e=>lista.filter(f=>f.estado===e).length)}
 return {lista,bloques,dentro,buscarParte,resumen}
}
export const terreno=p=>Math.max(...p.map(Math.abs))<=745
export const direccion=a=>[Math.sin(a),Math.cos(a)]
export const aUTM=(p,z)=>[437250+p[0],4572050+p[1],900+(z??height(p))]
export const origenLibre=(lugar=0)=>sitios[lugar][1].slice()
export function visitaLibre(carta){
 const r=.275
 let fijos=fixedObstacles(true,true)
 const estado={
   modo:'aire',capa:'modelo',coches:true,arboles:true,panorama:true,hora:11.5,etiquetas:true,
   rumbo:0,picada:0,radio:0,centro:[0,0],lugar:0,seleccion:null,pie:null,
   vertical:false,velocidad:[0,0],inclinacion:0
 }
 const e=estado
 const libre=p=>terreno(p)&&!wall(p,r+.006,true)&&!carta.buscarParte(p)&&!fijos.some(o=>nearObstacle(p,o,r+.024))
 function capas(coches,arboles){
   const antes=fijos
   fijos=fixedObstacles(coches,arboles)
   if(e.modo==='pie'&&fijos.some(o=>nearObstacle(e.pie,o,r))){fijos=antes;return false}
   Object.assign(e,{coches,arboles})
   return true
 }
 function calle(p){
   // Solo se proponen puntos sobre geometrías existentes. Se excluyen puentes,
   // túneles y tramos que la consulta no puede resolver a la altura correcta.
   const opciones=[]
   for(const [via,tipo,puntos,puente,tunel] of roads){
    if(puente||tunel)continue
    for(let i=1;i<puntos.length;i++){
     const a=puntos[i-1],b=puntos[i],q=closest(p,a,b),l=dist(q,p)
     if(l<62&&dist(a,b)>.1)opciones.push({a,b,q,l,via,tipo})
    }
   }
   opciones.sort((a,b)=>a.l-b.l)
   let mejor=null
   for(const {a,b,q,l,via,tipo}of opciones){
    if(mejor&&l>mejor.l)break
    const u=dist(a,b),x=(b[0]-a[0])/u,y=(b[1]-a[1])/u
    const iz=x*Math.sin(e.rumbo)+y*Math.cos(e.rumbo)<0?-1:1
    for(const t of [0,.45,-.45,.9,-.9,1.8,-1.8,3,-3]){
      const pos=[q[0]+x*t,q[1]+y*t],m=dist(p,pos)
      if((!mejor||m<mejor.l)&&dist(closest(pos,a,b),pos)<.001&&libre(pos))
       mejor={p:pos,a:Math.atan2(x*iz,y*iz),l:m,via,tipo}
    }
   }
   return mejor
 }
 function pie(p=e.centro,preferir=false){
   const punto=preferir&&sitios[e.lugar]?.[5]
   // Volver de un vuelo vertical conserva también el punto de la acera.
   // Volver al eje OSM perdería el lateral de la calle o el patio visitado.
   // Comprobar de nuevo la ocupación si se activaron coches o árboles.
   if(e.lugar===-1&&e.pie&&dist(e.pie,p)<.005&&e.apoyo&&
      !wall(e.pie,r-.0005,true,-Infinity,e.apoyo)&&!fijos.some(o=>nearObstacle(e.pie,o,r-.0005))){
     Object.assign(e,{modo:'pie',capa:'modelo',seleccion:null,velocidad:[0,0],desplazamiento:0})
     return true
   }
   const q=punto&&libre(punto)?{p:punto,a:sitios[e.lugar][6],l:0,pitch:sitios[e.lugar][7]}:calle(p)
   if(!q)return false
   Object.assign(e,{apoyo:{id:null,z:height(q.p)},pie:q.p.slice(),rumbo:q.a,modo:'pie',capa:'modelo',seleccion:null,desplazamiento:q.l,velocidad:[0,0],inclinacion:q.pitch??.03})
   return true
 }
 function subir(){
   if(e.modo!=='pie')return
   Object.assign(e,{modo:'aire',centro:e.pie.slice(),lugar:-1,seleccion:null,radio:85,picada:51*d,vertical:false,velocidad:[0,0]})
 }
 function lugar(i){
   if(!sitios[i])return
   const [,c,radio,picada,rumbo]=sitios[i]
   Object.assign(e,{modo:'aire',centro:c.slice(),lugar:i,radio,picada:picada*d,rumbo:rumbo*d,vertical:i===1,seleccion:null,velocidad:[0,0]})
 }
 function mover(dx,dy){
   if(!dx&&!dy)return
   const [x,y]=e.centro
   e.centro=[clamp(x+dx,-740,740),clamp(y+dy,-740,740)];e.lugar=-1
 }
 function paso(dt,x,y,corre=false){
   const [sen,cos]=direccion(e.rumbo)
   const f=(corre?4.2:1.65)/Math.max(1,Math.hypot(x,y))
   const u=(sen*y+cos*x)*f,v=(cos*y-sen*x)*f
   if(e.modo==='aire'){
    const k=dt*e.radio*.285
    mover(u*k,v*k);return
   }
   const a=e.velocidad,b=Math.hypot(u-a[0],v-a[1]),t=b?Math.min(1,dt*((x||y)?6:9.6)/b):0
   a[0]+=(u-a[0])*t;a[1]+=(v-a[1])*t
   if(Math.hypot(...a)<1e-5)return
   const p=e.pie,nivel={z:e.apoyo?.id?e.apoyo.z:height(p)}
   const c=move(p,[p[0]+a[0]*dt,p[1]+a[1]*dt],r,true,fijos,false,nivel)
   if(terreno(c)){e.pie=c;e.apoyo=nivel}
 }
 function detalle(p){
   const b=carta.buscarParte(p)
   const cara=cerca(p,b?b.fs:carta.lista,b?Infinity:.72)
   const d=b||carta.bloques[cara?.parte]
   e.seleccion={p,b:d,via:cara?.via||area(p),tramo:cara?.id}
   return e.seleccion
 }
 function registro(){
   const p=e.modo==='aire'?e.centro:e.pie
   return {...e,seleccion:e.seleccion&&{p:e.seleccion.p,parte:e.seleccion.b?.parte,tramo:e.seleccion.tramo},utm:aUTM(p,e.modo==='pie'&&e.apoyo?.id?e.apoyo.z:undefined),latlon:geografica(p),zona:zonaVisita(p,e.modo==='pie'?e.apoyo:null),apoyo:e.modo==='pie'?e.apoyo:null}
 }
 lugar(0)
 return {e,capas,registro,detalle,libre,calle,pie,subir,lugar,mover,paso}
}
