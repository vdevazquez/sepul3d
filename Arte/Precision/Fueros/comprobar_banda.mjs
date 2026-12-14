import {uvBanda,proyectorBanda} from './banda.js'
import {cargar} from './motor.mjs'
import LF01 from './LF01.json' with {type:'json'}
import perfil from './Perfil.json' with {type:'json'}
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const fd=n=>new URL(n,import.meta.url),sha=n=>createHash('sha256').update(readFileSync(fd(n))).digest('hex')
const red=x=>+x.toFixed(7),m=await cargar(true),g=m.superficie(LF01)
const e=LF01.eje,tr=proyectorBanda(e)
let acum=0
for(let i=0;i<e.length;i++){
 if(i)acum+=m.dist(e[i-1],e[i])
 assert(m.dist(tr(...e[i]),[acum,0])<1e-6)
}
const {position:p,uv}=g.attributes
const datos=new Float32Array(p.array)
uvBanda(g,e,LF01.periodo,LF01.origen_uv)
assert.deepEqual(datos,p.array)
let longitud=0,mejor=100,altura=0,peor=0,pp=[],pb=[],error=0
for(let i=0;i<g.index.array.length;i+=3){
 const f=Array.from(g.index.array.slice(i,i+3))
 const xy=f.map(k=>[p.getX(k),-p.getZ(k)])
 const st=f.map(k=>[uv.getX(k)*LF01.periodo,-uv.getY(k)*LF01.periodo])
 const q=xy.reduce(([x,y],[a,b])=>[x+a/3,y+b/3],[0,0])
 const z=f.reduce((a,k)=>a+p.getY(k)/3,0)
 altura=Math.max(altura,Math.abs(z-m.height(q)))
 for(let h=0;h<3;h++){
  const j=(h+1)%3,d=m.dist(xy[h],xy[j])
  if(d<.005)continue
  const c=m.dist(st[h],st[j])/d
  if(c>peor){peor=c;pp=[xy[h],xy[j]]}
  if(c<mejor){mejor=c;pb=[xy[h],xy[j]]}
  longitud=Math.max(longitud,d)
 }
}
const zonas=LF01.puntos
const area=Math.abs(zonas.reduce((s,[x,y],i)=>s+x*zonas[(i+1)%zonas.length][1]-y*zonas[(i+1)%zonas.length][0],0))/2
const control={metodo:'Three.js, tramado.js y proyección métrica sin navegador',origen:LF01.origen_uv,periodo:LF01.periodo,estaciones:e.length,vertices:p.count,triangulos:g.index.array.length/3,area: red(area),recortada:red(g.userData.area),vertical:red(g.userData.vertical),errorZ:red(altura),longitud:red(longitud),uv_menor:red(mejor),uv_mayor:red(peor),peor:pp,mejor:pb,
 sha256:Object.fromEntries(['LF01.json','banda.js','PieFueros.json','../../../PrototipoWeb/tramado.js'].map(r=>[r,sha(r)]))}
console.log(control)
assert(Math.abs(area-g.userData.area)<.0001)
assert(g.userData.vertical<.00001)
assert(altura<.00005)
assert(mejor>.55&&peor<1.55)
if(process.argv.includes('--guardar'))writeFileSync(fd('Banda.json'),JSON.stringify(control,null,1)+'\n')
