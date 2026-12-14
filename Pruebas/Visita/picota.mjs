import {fileURLToPath} from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {height,wall,move,fixedObstacles,path,roads,dist} from '../../PrototipoWeb/geo.js'
import {visitaLibre,cartografia,sitios} from '../../PrototipoWeb/territorio.js'
import {alturasVilla,alturaVilla,radio}from '../../PrototipoWeb/region.js'
import {parches} from '../../PrototipoWeb/parches.js'
import {strict as exigir}from 'node:assert'
const dst=resolve(process.argv[2]||fileURLToPath(new URL('./Picota',import.meta.url)))
mkdirSync(dst,{recursive:true})
const raiz=fileURLToPath(new URL('../../Arte/Villa/',import.meta.url))
const json=p=>JSON.parse(leer(raiz+p,'utf8'))
const carta=cartografia(),v=visitaLibre(carta)
const patch=parches[0]
const triangulosParche=patch.tri.map(t=>t.map(i=>patch.puntos[i]))
const {x0,y0,x1,y1}=patch
const area=(x1-x0)*(y1-y0)
let sup=0,error=0,comparadas=0,costura=0,peor
const aristas=new Map()
for(const [a,b,c]of triangulosParche){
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
console.log('interior',comparadas,error,peor)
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
const calle=path(roads.find(q=>q[5]==='46182707')[2])
const desde=calle.near([299.5,-43.43]).m,hasta=calle.near([252.5,-37.72]).m
const f=fixedObstacles(true,true)
const g=json('SanBartolome/Parapeto.json')
let choque=0,retos=0,margen=50
for(let j=1;j<g.parapeto_m.length;j++){
 const [x,y]=g.parapeto_m[j-1],[X,Y]=g.parapeto_m[j]
 const a=X-x,b=Y-y,u=Math.hypot(a,b)
 for(let k=1;k<11;k++)for(const lado of [-1,1]){
  const o=[x+a*k/11,y+b*k/11],n=[-lado*b/u,lado*a/u]
  let p=o.map((t,i)=>t+n[i]*.85)
  if(wall(p,.275,true))continue
  for(let m=0;m<70;m++)p=move(p,p.map((t,i)=>t-.019*n[i]),.275,true,f)
  const d=(p[0]-o[0])*n[0]+(p[1]-o[1])*n[1]
  margen=Math.min(margen,d)
  retos++
  if(d>.32)choque++
 }
}
console.log('muro',retos,choque,margen)
function probar(sentido){
 const posicion=t=>calle.at(sentido>0?desde+t:hasta-t)
 let curr=posicion(0),desvio=0,maxdz=0,punto,distancia=0
 const inicial=height(curr),long=hasta-desde
 const n=Math.ceil(long*60/1.65)
 for(let j=1;j<=n;j++){
    const destino=posicion(long*j/n)
    const proximo=move(curr,destino,.275,true,f)
    if(dist(proximo,destino)>desvio){desvio=dist(proximo,destino);punto=proximo}
    maxdz=Math.max(maxdz,Math.abs(height(proximo)-height(curr)))
    distancia+=dist(curr,proximo)
    curr=proximo
 }
 return {sentido,pasos:n,recorrido:distancia,desvio,fin:dist(curr,posicion(long)),punto,desnivel:height(curr)-inicial,dz_maximo:maxdz}
}
const recorridos=[probar(1),probar(-1)]
console.log(recorridos)
v.lugar(14)
exigir(v.pie(v.e.centro,true))
exigir(dist(v.e.pie,sitios[14][5])<.001)
const posiciones=[[254.96,-37.924],[257.78,-37.992],[259.56,-46.05],[284.62,-39.127],[301.15,-41.825],[272.14,-39.425],[258.36,-56.694]]
const controles=posiciones.map(p=>({p,z:height(p),bloqueo:wall(p,.275,true)?.id??null,parte:carta.buscarParte(p)?.id??null}))
console.log(carta.resumen)
exigir(retos>=134&&choque===retos&&margen>.445)
exigir(recorridos.every(a=>a.fin<.001&&a.desvio<.001&&a.dz_maximo<.009&&a.recorrido>47))
exigir(controles.every(a=>a.parte==null&&a.bloqueo==null))
for(const i of [1019,1020,1022])exigir.equal(carta.bloques[i].estado,2)
exigir.equal(carta.bloques[1021].estado,1)
const resultado={...carta.resumen,area_m2:area,triangulos:triangulosParche.length,aristas:contorno.length,comparadas,error,costura,retos,choque,margen,recorridos,controles}
guardar(resolve(dst,'Picota.json'),JSON.stringify(resultado,null,2)+'\n')
