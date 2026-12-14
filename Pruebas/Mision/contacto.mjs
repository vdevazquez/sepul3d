// Se repiten los itinerarios completos de recorrer.mjs sobre el mismo World.step.
// Se observan los discos físicos de los personajes al final de cada subpaso.
import {World,C} from '../../PrototipoWeb/motor.js'
import {dist,wall} from '../../PrototipoWeb/geo.js'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const datos={unidades:'metros y segundos',descripcion:'Distancia horizontal entre centros de cuerpos. Tolerancia física de medio milímetro. No comprueba el cruce de mangas o cola.',hz:C.simulacionHz,marcos:0,conRamal:0,conPeso:0,distancia:0,ajustes:{},paredes:0}
const paso=World.prototype.step
function comprobar(k,x,y,radio,w){
 const d=dist(x,y)
 const r=datos.ajustes[k]??={min:Infinity,radio,n:0,solapes:0}
 r.n++
 if(d<radio-.0005)r.solapes++
 if(d<r.min){r.min=d;r.margen=d-radio;r.instante=w.data.t;r.escena=w.data.lab?'ensayo':'maqueta';r.puntos=[x,y]}
}
World.prototype.step=function(...args){
 const antes=this.data.p,valor=paso.call(this,...args),d=this.data
 datos.marcos++
 datos.distancia+=dist(antes,d.p)
 if(d.s.ramal)datos.conRamal++
 if(this.state.carga>0)datos.conPeso++
 comprobar(d.s.ramal?'Elvira con ramal':'Elvira sin ramal',d.p,d.m,C.radioElvira+C.radioMula,this)
 const clientes=Array.from({length:this.state.cola},(_,i)=>'fila'+i)
 const ficha=[...this.state.activos,...clientes].map(k=>[k,this.pos[k]])
 for(const [i,n] of this.vecinos.gente.entries())if(n)ficha.push(['paso'+i,n.p])
 for(let i=0;i<ficha.length;i++){
  const [id,q]=ficha[i]
  comprobar('Elvira y '+id,d.p,q,C.radioElvira+.257,this)
  comprobar('Mula y '+id,d.m,q,C.radioMula+.257,this)
  if(wall(q,.2565,d.lab))datos.paredes++
  for(let j=0;j<i;j++)comprobar('Vecino con vecino',q,ficha[j][1],.514,this)
 }
 return valor
}
try{await import('./recorrer.mjs')}finally{World.prototype.step=paso}
datos.fallos=Object.entries(datos.ajustes).filter(([,v])=>v.solapes)
console.log(datos.marcos,datos.distancia.toFixed(3),'m',datos.paredes,'paredes',datos.fallos)
if(process.argv.includes('--guardar'))writeFileSync(new URL('contacto.json',import.meta.url),JSON.stringify(datos,null,2)+'\n')
assert.deepEqual(datos.fallos,[])
assert.equal(datos.paredes,0)
