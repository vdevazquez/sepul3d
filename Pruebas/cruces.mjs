/** Comprobar la nueva serie de entradas antes de filmar. Node, sin GPU.
 * El guion es exactamente el que recibe el navegador en pase.py --cruces.
 */
import {World,spawn} from '../PrototipoWeb/motor.js'
import {wall,main,hill,dist,height,techoPaso,bajoArco} from '../PrototipoWeb/geo.js'
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const fichero=k=>new URL(k,import.meta.url)
const codigo=k=>fs.readFileSync(fichero(k),'utf8')
const usar=k=>new Function('return ('+codigo(k)+'\n)')()
const control=usar('reproducir.js'),guion=usar('maniobra.js')
const suma=k=>createHash('sha256').update(codigo(k)).digest('hex')
globalThis.window=globalThis
const mundo=new World(spawn()),d=mundo.data
let choqueCamara=0,choquePersona=0,pasoMaximo=0,anterior,instante=0,vistas=[],minimo=100
const altura=(xyz)=>height(xyz)
globalThis.game={w:mundo,main,hill,opt:{gentle:false,eye:false},stage:{resize(){}},
  applyLayers:()=>assert(mundo.configure(false,true)),
  tick:(dt,u)=>mundo.step(dt,u),draw:()=>{
    const v=mundo.camera(0,false,false),pos=v.position,seq=i/60
    if(wall(pos,.12,true,v.z)||v.z<altura(pos)+.12||bajoArco(pos)&&v.z>techoPaso-.12)choqueCamara++
    if(wall(d.p,.2745,true))choquePersona++
    if(anterior){
      const dx=Math.hypot(dist(anterior.position,pos),anterior.z-v.z)
      if(dx>pasoMaximo){pasoMaximo=dx;instante=seq}
    }
    anterior=v
    if(i>=2100&&i<=3240)minimo=Math.min(minimo,dist(pos,d.m))
    if(i%30===0||[2487,2896,2934,3075].includes(i))vistas.push({s:seq,elvira:[...d.p],mula:[...d.m],ramal:d.s.ramal,
                       inclinacion:v.pitch,rumbo:v.yaw,camara:[...pos,v.z],brazo:v.arm})
  }}
guion()
const balcon=process.argv.includes('--balcon')
if(balcon)usar('balcon.js')()
control({kind:'ruta'})
for(let t=1;t<=6750&&legs;t++)advance(t)
console.log({eventos:record,cruces:controlesCruce.vecinos,antes:controlesCruce.antes,choqueCamara,choquePersona,pasoMaximo,instante,minimo})
assert.equal(record.length,5)
assert(record.slice(0,4).every(z=>z[1]===true))
assert(record[4][1]>186&&record[4][2]==='Fin del recorrido.')
assert(controlesCruce.antes)
assert.equal(choqueCamara+choquePersona,0)
for(const f of controlesCruce.vecinos)for(const k of ['elvira','mula']){
 assert(f[k].t<record[1][0]&&f[k].ramal&&f[k].distancia<2.5,JSON.stringify(f))
}
assert(minimo>1.28)
const resultado={alcance:'Control alternativo a 60 Hz, con la mula sujeta durante los dos cruces. Se registra la postura del ojo sin dibujar la escena.',
 sha256:Object.fromEntries(['reproducir.js','maniobra.js','../PrototipoWeb/motor.js','../PrototipoWeb/geo.js'].map(k=>[k,suma(k)])),
 eventos:record,cruces:controlesCruce.vecinos,segundaPersonaAtrasAlSoltar:controlesCruce.antes,choqueCamara,choquePersona,
 maximoDesplazamientoOjo_m:pasoMaximo,cuando_s:instante,minimaDistanciaMulaOjoEnCruceXY_m:minimo,vistas}
if(balcon)resultado.sha256['balcon.js']=suma('balcon.js')
if(process.argv.includes('--guardar'))fs.writeFileSync(fichero(balcon?'Web/balcon.json':'Web/cruces.json'),JSON.stringify(resultado,null,1)+'\n')

