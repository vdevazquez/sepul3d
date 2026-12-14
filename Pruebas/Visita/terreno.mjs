import {fileURLToPath} from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {createHash}from 'node:crypto'
import {height,wall,move,fixedObstacles,path,roads,dist,cuadricula,extendida} from '../../PrototipoWeb/geo.js'
import {visitaLibre,cartografia} from '../../PrototipoWeb/territorio.js'
import {alturasVilla,anteriores,faldones,ampliacion,alturaVilla,radio}from '../../PrototipoWeb/region.js'
import {caras,cortes,recorte} from '../../PrototipoWeb/niveles.js'
import {strict as exigir}from 'node:assert'
const dst=resolve(process.argv[2]||fileURLToPath(new URL('./Superficie',import.meta.url)))
mkdirSync(dst,{recursive:true})
const raiz=fileURLToPath(new URL('../../Arte/Villa/',import.meta.url))
const json=p=>JSON.parse(leer(raiz+p,'utf8'))
const terreno=json('Exterior/Terreno.json'),ini=json('Exterior/Claves.json')
const bytes=Buffer.from(alturasVilla.buffer)
const sha=createHash('sha256').update(bytes).digest('hex')
exigir.equal(sha,terreno.sha256_cm)
exigir.deepEqual([...anteriores.keys()],ini)
const adicionales=json('Faldones/Indices.json')
exigir.deepEqual([...faldones.keys()],adicionales)
exigir.deepEqual([...ampliacion.keys()],[...new Set([...ini,...adicionales])])
for(const [id,p] of ampliacion)exigir.equal(faldones.get(id)||anteriores.get(id),p)
const carta=cartografia(),v=visitaLibre(carta)
const base={visita:extendida,sha256_cm:sha,originales:ini.length,recuperados:ampliacion.size,con_planos:faldones.size}
let junta=0
for(const x of [-152.5,152.5])for(let i=-610;i<=610;i++){
 for(const [a,b]of [[x,i*.25],[i*.25,x]])junta=Math.max(junta,Math.abs(alturaVilla(a,b)-cuadricula([a,b])))
}
exigir(junta<.001)
let sup=0,error=0,comparadas=0
const aristas=new Map()
for(const [a,b,c]of caras){
 const S=((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))*.5
 exigir(S>0)
 sup+=S
 for(const [u,w]of [[a,b],[b,c],[c,a]]){
   const clave=[u.join(' '),w.join(' ')].sort().join('/')
   aristas.set(clave,(aristas.get(clave)||0)+1)
 }
 for(let i=0;i<=6;i++)for(let j=0;j<=6-i;j++){
   const p=a.map((x,k)=>(i*x+j*b[k]+(6-i-j)*c[k])/6)
   error=Math.max(error,Math.abs(alturaVilla(...p)-p[2]));comparadas++
 }
}
const {x0,x1,y0,y1,paso}=recorte
exigir(Math.abs(sup-(x1-x0)*(y1-y0))<1e-6)
exigir(error<.00001)
const contorno=[...aristas].filter(([,n])=>n===1)
exigir.equal(contorno.length,2*((x1-x0)+(y1-y0))/paso)
let costura=0
for(const [k]of contorno){
 const v=k.split('/').map(q=>q.split(' ').map(Number))
 for(const [x,y,z]of v){
   exigir(x===x0||x===x1||y===y0||y===y1)
   const indice=Math.round((radio-y)/paso)*1197+Math.round((radio+x)/paso)
   costura=Math.max(costura,Math.abs(z-alturasVilla[indice]*.01))
 }
}
exigir(costura<.001)
const via=roads.find(q=>q[5]==='292662914')
const p=path(via[2])
const a=p.near([293,-55.86]).m,b=p.near([232,-55.86]).m
const f=fixedObstacles(true,true)
const t=[a,...p.s.filter(x=>x>a&&x<b),b].map(x=>p.at(x))
const calle=path(t)
const red=x=>+x.toFixed(5)
function probar(sentido){
 const posicion=t=>calle.at(sentido>0?t:calle.length-t)
 let curr=posicion(0),desvio=0,maxdz=0,punto,distancia=0
 const inicial=height(curr)
 const n=Math.ceil(calle.length*60/1.65)
 for(let j=1;j<=n;j++){
    const destino=posicion(calle.length*j/n)
    const proximo=move(curr,destino,.275,true,f)
    if(dist(proximo,destino)>desvio){desvio=dist(proximo,destino);punto=proximo}
    maxdz=Math.max(maxdz,Math.abs(height(proximo)-height(curr)))
    distancia+=dist(curr,proximo)
    curr=proximo
 }
 return {sentido,pasos:n,recorrido:red(distancia),desvio_max_m:red(desvio),fin:red(dist(curr,posicion(calle.length))),posicion_desvio:punto?.map(red),desnivel:red(height(curr)-inicial),dz_maximo:red(maxdz)}
}
const recorridos=[probar(1),probar(-1)]
let retos=0
for(const tramo of cortes){
 const [x,y]=tramo[0].map((e,i)=>(e+tramo[1][i])*.5)
 for(const dir of [-1,1]){
    let p=[x,y+dir*.61]
    if(!v.libre(p))continue
    for(let i=0;i<60;i++)p=move(p,[x,p[1]-.021*dir],.275,true,f)
    exigir((p[1]-y)*dir>.26,'Se atravesó el borde en '+x)
    retos++
 }
}
const resumen={...base,junta_m:junta,frente:{caras:caras.length,area_m2:red(sup),borde:contorno.length,aristas:[...aristas.values()].filter(n=>n>2).length,
       interpolaciones:comparadas,desfase_m:error,costura_m:costura,segmentos_de_colision:cortes.length,pruebas_laterales:retos},
       eje_OSM:via[5],longitud:calle.length,recorridos}
console.log(resumen)
exigir(recorridos.every(a=>a.desvio_max_m<.001&&a.dz_maximo<.009&&a.fin<.001),'Continuidad en ambas direcciones')
guardar(dst+'/SanBartolome.json',JSON.stringify(resumen,null,2)+'\n')
