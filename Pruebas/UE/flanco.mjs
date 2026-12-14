// Cerca de paredes, reorientación, desplazamiento tangencial y paso rechazado.
// Las pruebas no simulan personajes móviles ni alteran datos de la partida.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {wall,wallTramo,onStairs,clear,dist} from '../../PrototipoWeb/geo.js'
import {offset} from "../../PrototipoWeb/motor.js"
import {orientar,admitir,cuello,despeje} from '../../PrototipoWeb/contactoMula.js'

const {lugares}=JSON.parse(readFileSync(new URL('../Figuras/Continuidad/Hilo/Flanco/Lugares.json',import.meta.url)))
const casos=[]
let inversiones=0,laterales=0,retenidos=0
const espacio=(v,extra=.24)=>Math.min(extra,...[v,v[3].grupa,v[3].flanco].map(([a,r,,e])=>{
 const h=wallTramo(a,e.extremo,r+extra,true)
 return h?h.d-r:extra
}))
for(const a of lugares){
 for(let i=0;i<96;i++){
  const m=a.m,giro=a.ma+2*Math.PI*(i+.134)/96,p=a.p
  const dt=1/[30,60,120][i%3]
  if(wall(m,.601,true)||onStairs(m)||!clear(m,p,.1,true))continue
  for(const signo of [1,-1]){
   const d={lab:true,s:{ramal:true},m,p,ma:giro}
   const antes=cuello(m,giro)
   const delta=(2.62+.41*Math.sin(i))*signo
   const cuanto=dt*2.9
   d.ma=orientar(d,giro+delta,cuanto)
   const correccion=d.ma-giro
   const meta=offset(m,d.ma,.7*dt)
   const salida=admitir(d,giro,meta,antes,dt,[])
   const final=cuello(salida,d.ma)
   assert(despeje(p,final)>=Math.min(.0001,despeje(p,antes))-1.e-9)
   assert(espacio(final)>=Math.min(0,espacio(antes))-1.e-9)
   if(correccion*delta<0)++inversiones
   if(Math.abs(d.ma-giro-correccion)>1.e-8)++retenidos
   else if(dist(salida,meta)>1.e-6)++laterales
   casos.push([m,p,giro,delta,cuanto,correccion,dt,meta,salida,d.ma,espacio(antes),espacio(final)].flat().map(q=>+q.toFixed(11)).join(' '))
  }
 }
}
console.log('113 OK  Giro junto a muros ·',casos.length,'propuestas,',inversiones,'cambios de sentido,',laterales,'pasos laterales y',retenidos,'giros acotados.')
assert(casos.length>=1024&&inversiones>20&&laterales>2&&retenidos>20)
const tabla=casos.length+'\n'+casos.join('\n')+'\n',ruta=new URL('./flanco.txt',import.meta.url)
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(ruta,'utf8'),tabla)
else writeFileSync(ruta,tabla)
