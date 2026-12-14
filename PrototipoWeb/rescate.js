// Solo se ejecuta al recuperar un guardado en un recinto ahora segregado.
// La línea de apoyo es la cara exterior de la tapia, de oeste a este. Cada
// normal izquierda apunta al espacio público. El relieve se conserva.
import {closest,parts,dist,lerp,wall,invadido,clear,onStairs,height,enCierre,tapia,hill,fixedObstacles,nearObstacle} from './geo.js'
import C from './control.json' with {type:'json'}
import recinto from '../Arte/Subida/Frentes/Bordes/Recinto.json' with {type:'json'}
// El muestreo discreto de clear no garantiza por sí solo el margen en las
// esquinas de estas dos parcelas ni en las juntas de la tapia. Comprobar
// además la distancia mínima entre segmentos como en el núcleo de Unreal.
const fachadas=parts.slice(506,508).flatMap(p=>p[1])
function corredor(a,b,r,anillos){
 const lado=([x,y],[u,v],[p,q])=>(u-x)*(q-y)-(v-y)*(p-x)
 for(const anillo of anillos)for(let i=0,j=anillo.length-1;i<anillo.length;j=i++){
  const c=anillo[j],d=anillo[i]
  if(lado(a,b,c)*lado(a,b,d)<0&&lado(c,d,a)*lado(c,d,b)<0)return false
  if(dist(a,closest(a,c,d))<r||dist(b,closest(b,c,d))<r||dist(c,closest(c,a,b))<r||dist(d,closest(d,a,b))<r)return false
 }
 return true
}
const radios=[C.radioElvira,C.radioMula],cache=new Map()
function sitios(k,juntos){
 const clave=k+':'+Number(juntos)
 if(cache.has(clave))return cache.get(clave)
 const r=radios[k],sitios=[],obst=fixedObstacles(true,true)
 for(let i=1;i<tapia.length;i++){
  const a=tapia[i-1],b=tapia[i],l=dist(a,b)
  const n=[(a[1]-b[1])/l,(b[0]-a[0])/l]
  const pasos=Math.ceil(l/.16)
  for(let j=0;j<=pasos;j++){
   const p=lerp(a,b,j/pasos)
   for(const margen of [.09,.38,.76,1.22]){
    const q=[p[0]+n[0]*(r+margen),p[1]+n[1]*(r+margen)]
    if((k||juntos)&&onStairs(q))continue
    if(hill.near(q).d>5.8||wall(q,r+.04,true)||invadido(q,r+.04))continue
    if(obst.some(o=>nearObstacle(q,o,r+.04)))continue
    sitios.push({q,z:height(q)})
   }
  }
 }
 cache.set(clave,sitios)
 return sitios
}
function ordenar(pos,k,juntos){
 const z=height(pos)
 const lista=sitios(k,juntos).map(({q,z:h})=>({q,peso:dist(pos,q)**2+.35*(h-z)**2}))
 return lista.sort((a,b)=>a.peso-b.peso)
}
export function salvarGiro(d,revisar){
 const juntos=d.s.ramal,inicial=[d.p,d.m]
 const cambiar=inicial.map((p,k)=>enCierre(p,radios[k]-.0005))
 if(!cambiar.some(Boolean))return false
 // Al mover a la arriera no se traslada la mula que quedó en el pueblo.
 // Si se sujetaba el ramal, se exige un segmento libre entre ambas.
 const candidatos=inicial.map((p,k)=>cambiar[k]?ordenar(p,k,juntos):[{q:revisar(p,radios[k]-.0005,!!k),peso:0,libre:true}])
 function viable(c,i){
  return c.libre??(c.libre=clear(inicial[i],c.q,.045,false)&&corredor(inicial[i],c.q,.045,fachadas))
 }
 function par(){
  let best=Infinity,resultado
  for(const a of candidatos[0]){
   if(a.peso>=best)break
   if(!viable(a,0))continue
   for(const b of candidatos[1]){
    const peso=a.peso+b.peso
    if(peso>=best)break
    const l=dist(a.q,b.q)
    if(l<radios[0]+radios[1]+.06||juntos&&l>3.1)continue
    if(!viable(b,1)||juntos&&(!clear(a.q,b.q,.1,true)||!corredor(a.q,b.q,.1,[recinto.cierre_bruto])))continue
    best=peso;resultado=[a.q.slice(),b.q.slice()]
    break
   }
  }
  return resultado
 }
 let salida=par()
 if(!salida&&juntos){
  // La persona exterior puede estar tras el giro a poca distancia en planta.
  // Se conservan las dos cargas y la unión del ramal en el mismo lado del muro.
  if(!cambiar[0])candidatos[0]=ordenar(d.p,0,true)
  if(!cambiar[1])candidatos[1]=ordenar(d.m,1,true)
  salida=par()
 }
 if(!salida)throw Error('La posición del giro de El Salvador requiere una revisión del guardado.')
 ;[d.p,d.m]=salida
 d.trail=[]
 if(juntos)d.ma=Math.atan2(d.p[0]-d.m[0],d.p[1]-d.m[1])
 return true
}
