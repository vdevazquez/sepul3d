// Cota inferior de los prismas con remate medido y sin nivel de arranque.
// Se consulta tanto el apoyo de la referencia como el de la visita ampliada.
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath}from 'node:url'
import {createHash} from 'node:crypto'
import {strict as exigir}from 'node:assert'
import {height,original,dist,lerp,extendida}from '../../PrototipoWeb/geo.js'
const raiz=fileURLToPath(new URL('../../',import.meta.url))
const dst=fileURLToPath(new URL('./PrismasVilla.json',import.meta.url))
const resultado={}
exigir(extendida)
for(const ruta of ['SanBartolome/Limites.json','LaPena/Obstaculos.json']){
 const fuente='Arte/Villa/'+ruta
 const bytes=readFileSync(raiz+fuente)
 const bases=JSON.parse(bytes).map(({puntos,Zinferior,Zsuperior:z,alto},objeto)=>{
    exigir(Number.isFinite(z)&&Zinferior==null&&Number.isFinite(alto))
    const muestras=[]
    puntos.forEach((p,i)=>{
       const q=puntos[(i+1)%puntos.length],n=Math.ceil(dist(p,q)/.125)
       for(let j=0;j<n;j++)muestras.push(lerp(p,q,j/n))
    })
    const cm=p=>Math.floor(1e3*p)/1e3
    const minimo=cm(Math.min(...muestras.map(original))),visita=cm(Math.min(...muestras.map(height)))
    const base=cm(Math.min(minimo-.12,visita-.12,z-alto))
    exigir(z-base>.04&&z-base<=12)
    return {objeto,base,techo:z,referencia:minimo,visita,muestras:muestras.length}
 })
 resultado[fuente]={sha256:createHash('sha256').update(bytes).digest('hex'),bases}
 console.log(ruta,bases.length,bases.reduce((t,b)=>t+b.muestras,0))
}
const s=JSON.stringify(resultado,null,2)+'\n'
if(process.argv.includes('--comprobar'))exigir.equal(readFileSync(dst,'utf8'),s)
else writeFileSync(dst,s)
