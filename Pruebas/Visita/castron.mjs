// Comprueba los cuatro accesos y la calle central y su uso por el control real de Visitar.
import {fileURLToPath} from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {strict as exigir}from 'node:assert'
import {height,wall,move,fixedObstacles,path,roads,dist} from '../../PrototipoWeb/geo.js'
import {visitaLibre,cartografia,sitios,enPlano} from '../../PrototipoWeb/territorio.js'
import {ejemplares} from '../../PrototipoWeb/silva.js'
import {trazos,signo} from '../../PrototipoWeb/instrumentos.js'
import {alturasVilla,alturaVilla,radio}from '../../PrototipoWeb/region.js'
import {triangulosParche,parches,miradaEscalera} from '../../PrototipoWeb/parches.js'
const dst=resolve(process.argv[2]||fileURLToPath(new URL('./Castron',import.meta.url)))
mkdirSync(dst,{recursive:true})
const raiz=fileURLToPath(new URL('../../Arte/Villa/Castron/',import.meta.url))
const json=p=>JSON.parse(leer(raiz+p,'utf8'))
const carta=cartografia(),v=visitaLibre(carta)
const f=fixedObstacles(true,true)
const F=json('Casas.json')
const edificacion=json('Cotejo.json')
function marco(k){
 const {marco:[[E,N],centro,[E1,N1]],orientacion:s}=F.cuerpos[k]
 const longitud=Math.hypot(E1-E,N1-N)
 const a=(E1-E)/longitud,b=(N1-N)/longitud,c=b*s,d=-a*s
 const en=(u,v)=>[E+a*u+c*v,N+b*u+d*v]
 const uv=([x,y])=>[(x-E)*a+(y-N)*b,(x-E)*c+(y-N)*d]
 return {en,uv}
}
let {en,uv}=marco('Impares')
const reporte={...carta.resumen,recortes:[],estaciones:[],pisadas:[],edificios:[],pavimento:[]}
exigir.equal(signo.length,sitios.length)
exigir(signo.every(i=>trazos[i]))
const grupos=json('Copas.json').grupos,hojas=ejemplares()
const pol=json('Calle.json').poligonos,jardines=pol.slice(-12,-6),calzada=pol[0]
const enCalzada=hojas.filter(o=>o.pie&&enPlano(o.pie,calzada))
exigir.equal(enCalzada.length,0)
const pies=[]
for(const q of grupos){
 const m=hojas.filter(i=>i.x===q.x&&i.y===q.y)
 exigir.equal(m.length,1)
 exigir.deepEqual(m[0].pie,q.apoyo)
 if(!q.apoyo)continue
 const jardin=jardines.findIndex(p=>enPlano(q.apoyo,p))
 exigir(jardin>=0,JSON.stringify(q.apoyo))
 pies.push({pie:q.apoyo,jardin,copa:[q.x,q.y]})
}
exigir.equal(pies.length,8)
reporte.plantacion={grupos:grupos.length,pies,dentro_de_la_calzada:enCalzada.length}
for(const t of json('Accesos.json').suelos){
 const {x0,y0,x1,y1}=t,area=(x1-x0)*(y1-y0)
 const index=parches.findIndex(p=>p.x0===x0&&p.y0===y0)
 exigir(index>=0);exigir.deepEqual(parches[index],t)
 let sup=0,error=0,comparadas=0,costura=0,peor
 const aristas=new Map()
 for(const f of t.tri){
   const [a,b,c]=f.map(k=>t.puntos[k])
   const S=((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))*.5
   exigir(S>0)
   sup+=S
   for(const [u,w]of [[a,b],[b,c],[c,a]]){
     const clave=[u.join(' '),w.join(' ')].sort().join('/')
     aristas.set(clave,(aristas.get(clave)||0)+1)
   }
   for(let i=0;i<=7;i++)for(let j=0;j<=7-i;j++){
     const p=a.map((x,k)=>(i*x+j*b[k]+(7-i-j)*c[k])/7)
     const z=alturaVilla(...p),dif=Math.abs(z-p[2])
     if(dif>error){error=dif;peor=[p,z]}
     comparadas++
   }
 }
 exigir(Math.abs(sup-area)<1e-6)
 exigir(error<.00001)
 const contorno=[...aristas].filter(([,n])=>n===1)
 exigir.equal(contorno.length,2*((x1-x0)+(y1-y0))/1.25)
 for(const [k]of contorno){
   const v=k.split('/').map(q=>q.split(' ').map(Number))
   for(const [x,y,z]of v){
     exigir(x===x0||x===x1||y===y0||y===y1)
     const indice=Math.round((radio-y)/1.25)*1197+Math.round((radio+x)/1.25)
     costura=Math.max(costura,Math.abs(z-alturasVilla[indice]*.01))
   }
 }
 exigir(costura<.0001)
 reporte.recortes.push({area,tri:t.tri.length,borde:contorno.length,comparadas,error,costura,peor})
}
for(const i of [18,19,20]){
 const p=sitios[i][5]
 v.lugar(i);exigir(v.pie(undefined,true))
 exigir(v.libre(p));exigir(dist(v.e.pie,p)<.00001)
 reporte.estaciones.push({i,nombre:sitios[i][0],p,uv:uv(p),z:height(p)})
}
for(const i of [434,435,436,437]){
 const b=carta.bloques[i]
 exigir.equal(b.estado,2)
 reporte.edificios.push([i,b.estado,b.conFrente.map(j=>j.id)])
}
const mosaico=json('Pavimento.json')
for(const [nombre,{puntos,caras,separacion,superficie_en_planta:superficie}] of Object.entries(mosaico)){
 if(!caras)continue
 let maximo=-Infinity,minimo=Infinity,s=0
 for(const tri of caras){
   const p=tri.map(i=>puntos[i])
   const [a,b,c]=p
   s+=Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))*.5
   for(let i=0;i<=3;i++)for(let j=0;j<=3-i;j++){
     const [u,v,z]=a.map((x,k)=>(i*x+j*b[k]+(3-i-j)*c[k])/3)
     const h=z-height([u,v])
     maximo=Math.max(maximo,h);minimo=Math.min(minimo,h)
   }
 }
 console.log(nombre,minimo,maximo,s)
 exigir(Math.abs(s-superficie)<.0002)
 exigir(minimo>separacion-.00008&&maximo<separacion+.00008)
 reporte.pavimento.push({nombre,superficie:s,maximo,minimo,tri:caras.length})
}
function recorrer(nombre,desde,hasta,tasa,corre,parada=false){
 const inicio=en(...desde),fin=en(...hasta),dx=fin[0]-inicio[0],dy=fin[1]-inicio[1]
 const r=dist(inicio,fin)
 Object.assign(v.e,{pie:inicio.slice(),modo:'pie',velocidad:[0,0],rumbo:Math.atan2(dx,dy)})
 const ojos=p=>miradaEscalera(p,height)
 let d=0,z=height(inicio),h=ojos(inicio),dz=0,dh=0,k=0
 for(;k<tasa*64&&d<r;k++){
   const p=v.e.pie
   v.paso(1/tasa,0,1,corre)
   if(dist(p,v.e.pie)<.000001)break
   d+=dist(p,v.e.pie)
   const z1=height(v.e.pie),h1=ojos(v.e.pie)
   dz=Math.max(dz,Math.abs(z1-z));dh=Math.max(dh,Math.abs(h1-h))
   z=z1;h=h1
   if(parada&&wall(v.e.pie,.27525,true)?.id===parada)break
 }
 const finLocal=uv(v.e.pie)
 console.log(nombre,tasa,corre,d,finLocal,z-height(inicio),dz,dh)
 if(parada){
    exigir(Math.abs(finLocal[0]-hasta[0])<.026&&Math.abs(finLocal[1]-.275)<.056,JSON.stringify(finLocal))
    exigir(wall(v.e.pie,.282,true)?.id===parada)
    exigir(z-height(inicio)>.12)
 }else exigir(dist(fin,v.e.pie)<(corre?4.201:1.651)/tasa+.001)
 exigir(dh<(corre?.117:.056)*60/tasa)
 reporte.pisadas.push({nombre,tasa,corre,inicio,fin:v.e.pie,finLocal,d,pasos:k,desnivel:z-height(inicio),maximoSuelo:dz,maximoOjos:dh})
}
for(const tasa of [30,60,120])for(const corre of [false,true]){
 for(const i of [1,2,3,4]){
   const k=i%2?'Impares':'Pares'
   ;({en,uv}=marco(k))
   const {eje_u,parte}=edificacion[i]
   for(const dx of [-.47,0,.47]){
     const x=eje_u+dx
     recorrer('Portal '+i+' U '+dx,[x,8.678],[x,0.],tasa,corre,parte)
     const p=reporte.pisadas.at(-1)
     recorrer('Vuelta '+i+' U '+dx,p.finLocal,[x,8.678],tasa,corre)
   }
 }
 // Eje OSM 222653969. Se conserva incluso su oblicuidad mínima respecto a los muros.
 const p=uv([-85.33,534.01]),r=uv([-81.95,569.22])
 recorrer('Calle al norte',p,r,tasa,corre)
 recorrer('Calle al sur',r,p,tasa,corre)
}
guardar(resolve(dst,'Castron.json'),JSON.stringify(reporte,null,2)+'\n')
console.log(reporte.recortes,reporte.estaciones,reporte.pisadas.length)
