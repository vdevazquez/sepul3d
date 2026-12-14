// Reproduce los dos acercamientos y las dos entregas de la prueba de porte.
// Mide contra las nuevas envolventes. No escribe partidas ni aplica cambios al personaje.
import {caso,paso,huella} from '../../../Pruebas/Porte/mesa.mjs'
import {dist,closest} from '../../../PrototipoWeb/geo.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const dir=new URL('./',import.meta.url),file=q=>new URL(q,dir)
const leer=p=>JSON.parse(readFileSync(file(p)))
const obra=leer('Ocupacion.json').ocupacion
const formas={
  Curva:leer('Prismas.json').map(q=>q.puntos),
  Peana:leer('PrismasPeana.json').map(q=>q.puntos),
  PeanaMaxima:[obra.reserva_observacional.limite.puntos],
  ReservaAlta:[obra.comprobacion_alta.puntos]
}
const control=['PrismasPeana.json','Prismas.json','Ocupacion.json','../../../Pruebas/Porte/mesa.mjs',...['motor','porte','geo','figuras'].map(n=>'../../../PrototipoWeb/'+n+'.js')]
const sha=p=>createHash('sha256').update(readFileSync(file(p))).digest('hex')
const origen=Object.fromEntries(control.map(p=>[p,sha(p)]))
function borde(p,pol) {
 let r=Infinity,l=0,pos=false
 for(let k=0;k<pol.length;k++){
  const a=pol[k],b=pol[(k+1)%pol.length],s=Math.sign((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))
  if(s&&l&&l*s<0) pos=true
  if(s)l=s
  r=Math.min(r,dist(p,closest(p,a,b)))
 }
 return pos?r:-r
}
function medidas(dato,cerca){
 const bandas={pie:.275,saco:.36,ojo:.19}
 const minimos={}
 for(const [k,r] of Object.entries(bandas)) {
  let m=Infinity,en
  for(const q of dato.datos){
   const b=Math.min(...cerca.map(f=>borde(q[k],f)))-r
   if(m>b){m=b;en=q.t}
  }
  minimos[k]={radio:r,holgura_m:+m.toFixed(5),t:en}
 }
 return minimos
}
const experimentos=[]
for(const carga of [true,false])for(const num of [1,2])for(const suave of [false,true]) {
 const q=paso(caso(num,carga),{rapido:true,suave},60)
 const c={caso:q.caso,suave,estado:q.partida,duracion:q.duracion,lecturas:q.datos.length,sha_traza:huella(q.datos)}
 for(const [k,g] of Object.entries(formas))c[k]=medidas(q,g)
 for(const forma of Object.keys(formas))assert(Object.values(c[forma]).every(m=>m.holgura_m>1))
 experimentos.push(c)
}
for(const [n,h] of Object.entries(origen))assert.equal(sha(n),h)
const informe={criterio:'Maniobras del controlador y las figuras a 60 Hz. Distancias en planta al contorno menos los radios de control. Peana corresponde al contorno de juego. PeanaMaxima y ReservaAlta son envolventes adicionales de contraste. Se conserva la huella de cada traza.',origen,experimentos}
if(process.argv[2])writeFileSync(process.argv[2],JSON.stringify(informe,null,1)+'\n')
for(const x of experimentos)console.log(x.caso,x.suave,x.lecturas,...Object.keys(formas).map(k=>Object.values(x[k]).map(v=>v.holgura_m)))
