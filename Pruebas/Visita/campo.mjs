// Comprueba los dos recortes de superficie y su uso por el control real de Visitar.
import {fileURLToPath} from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {strict as exigir}from 'node:assert'
import {height,wall,move,fixedObstacles,path,roads,dist} from '../../PrototipoWeb/geo.js'
import {visitaLibre,cartografia,sitios} from '../../PrototipoWeb/territorio.js'
import {alturasVilla,alturaVilla,radio}from '../../PrototipoWeb/region.js'
import {triangulosParche,parches,miradaEscalera} from '../../PrototipoWeb/parches.js'
const dst=resolve(process.argv[2]||fileURLToPath(new URL('./LaPena',import.meta.url)))
mkdirSync(dst,{recursive:true})
const raiz=fileURLToPath(new URL('../../Arte/Villa/LaPena/',import.meta.url))
const json=p=>JSON.parse(leer(raiz+p,'utf8'))
const carta=cartografia(),v=visitaLibre(carta)
const f=fixedObstacles(true,true)
const {origen_interno_m:[E,N],ejes:[[a,b],[c,d]]}=json('Cubiertas.json')
const angulo=Math.atan2(c,d)
const en=(u,v)=>[E+a*u+c*v,N+b*u+d*v]
const uv=([x,y])=>[(x-E)*a+(y-N)*b,(x-E)*c+(y-N)*d]
const reporte={...carta.resumen,recortes:[],estaciones:[],pisadas:[],edificios:[],pavimento:[]}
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
for(const i of [10,15,16,17]){
 const p=sitios[i][5]
 v.lugar(i);exigir(v.pie(undefined,true))
 exigir(v.libre(p));exigir(dist(v.e.pie,p)<.00001)
 reporte.estaciones.push({i,nombre:sitios[i][0],p,uv:uv(p),z:height(p)})
}
for(const i of [428,429,430,431,432,433]){
 const b=carta.bloques[i]
 exigir.equal(b.estado,[429,430,433].includes(i)?2:1)
 reporte.edificios.push([i,b.estado,b.conFrente.map(j=>j.id)])
}
const mosaico=json('Pavimento.json')
for(const [nombre,{puntos,caras,superficie_en_planta:superficie}] of Object.entries(mosaico)){
 if(!caras)continue
 let maximo=-Infinity,minimo=Infinity,s=0
 for(const tri of caras){
   const p=tri.map(i=>puntos[i])
   const [a,b,c]=p
   s+=Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))*.5
   for(let i=0;i<=3;i++)for(let j=0;j<=3-i;j++){
     const [u,v,z]=a.map((x,k)=>(i*x+j*b[k]+(3-i-j)*c[k])/3)
     const h=z-height(en(u,v))
     maximo=Math.max(maximo,h);minimo=Math.min(minimo,h)
   }
 }
 console.log(nombre,minimo,maximo,s)
 exigir(Math.abs(s-superficie)<.0002)
 exigir(minimo>.00797&&maximo<.01703)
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
 }
 const finLocal=uv(v.e.pie)
 console.log(nombre,tasa,corre,d,finLocal,z-height(inicio),dz,dh)
 if(parada){
    exigir(Math.abs(finLocal[0]-10.318)<.017&&Math.abs(finLocal[1]-.836)<.001)
    exigir(wall(v.e.pie,.277,true)?.id===433)
    exigir(z-height(inicio)>.368)
 }else exigir(dist(fin,v.e.pie)<(corre?4.201:1.651)/tasa+.001)
 if(nombre.includes('lateral'))exigir(Math.abs(z-height(inicio))>1.124)
 exigir(dh<(corre?.117:.056)*60/tasa)
 reporte.pisadas.push({nombre,tasa,corre,inicio,fin:v.e.pie,finLocal,d,pasos:k,desnivel:z-height(inicio),maximoSuelo:dz,maximoOjos:dh})
}
for(const tasa of [30,60,120])for(const corre of [false,true]){
 for(const y of [-.727,-2.131,-3.597]){
    recorrer('Bajada lateral',[22.82,y],[27.428,y],tasa,corre)
    recorrer('Subida lateral',[27.428,y],[22.82,y],tasa,corre)
 }
 for(const x of [25.427,26.968,27.866]){
    recorrer('Rampa hacia la plaza',[x,-3.489-(x<26.4?1.18:0)],[x,-12.134],tasa,corre)
    recorrer('Rampa hacia el ábside',[x,-12.134],[x,-3.489-(x<26.4?1.18:0)],tasa,corre)
 }
 recorrer('Paso bajo el muro',[29.61,-15.974],[29.61,-4.283],tasa,corre)
 recorrer('Borde superior',[27.41,-16.934],[27.41,-10.844],tasa,corre)
 for(const i of [16,17]){
   const [x,y]=uv(sitios[i][5]),a=sitios[i][6]-angulo,t=i===16?8.103:9.896
   recorrer('Llegada directa '+i,[x,y],[x+t*Math.sin(a),y+t*Math.cos(a)],tasa,corre)
   const alto=height(en(x+t*Math.sin(a),y+t*Math.cos(a)))
   const bajo=height(sitios[i][5])
   exigir(alto>75.89&&alto<76.06&&bajo<74.88)
   exigir(Math.abs(reporte.pisadas.at(-1).desnivel-(alto-bajo))<.035)
   recorrer('Regreso directo '+i,[x+t*Math.sin(a),y+t*Math.cos(a)],[x,y],tasa,corre)
   exigir(Math.abs(reporte.pisadas.at(-1).desnivel-(bajo-alto))<.035)
 }
 recorrer('Reja del santuario',[10.318,-11.573],[10.318,1.66],tasa,corre,true)
 recorrer('Llegada desde el jardín',uv(sitios[10][5]),[10.318,-1.827],tasa,corre)
}
reporte.laterales=[]
for (const y of [-6.5,-9,-11.32,-14.53,-16.94])for(const signo of [-1,1]){
 const u=28.4608+.06564*(y+12)
 let p=en(u+signo,y)
 for(let i=0;i<36;i++)p=move(p,[p[0]-a*signo*.055,p[1]-b*signo*.055],.275,true,f)
 const [x,t]=uv(p)
 reporte.laterales.push({y,signo,x,distancia:(x-u)*signo,desvio:t-y})
 exigir((x-u)*signo>.364&&Math.abs(t-y)<.173)
}
const registros=[]
for(const o of json('Obstaculos.json')){
 for(const [i,p]of o.puntos.entries()){
    const q=o.puntos[(i+1)%o.puntos.length]
    for(const t of [.163,.451,.93]){
       const u=[p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]
       const k=wall(u,.025,true)
       exigir(k&&k.d<.00001)
       registros.push(k.id)
    }
 }
}
reporte.contactos=registros.length
guardar(resolve(dst,'Campo.json'),JSON.stringify(reporte,null,2)+'\n')
console.log(reporte.recortes,reporte.estaciones,reporte.contactos)
