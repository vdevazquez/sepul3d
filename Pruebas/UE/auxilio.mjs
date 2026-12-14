// Posiciones del banco de socorro sin sobreescribir los guardados de partida.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {World,restore,offset} from '../../PrototipoWeb/motor.js'
import {clear,dist,wall,nearObstacle,onStairs,pasoLab,roads} from '../../PrototipoWeb/geo.js'
import {cuello,despeje as hueco} from '../../PrototipoWeb/contactoMula.js'
const base=JSON.parse(readFileSync(new URL('../Mision/Partidas/05_Camino_del_Trigo.json',import.meta.url)))
const datos=[]
const punto=p=>[p[1]*100,p[0]*100]
let sin=0,traslado=0,denegada=0
for(const s of [4,6,12,19,27,34,44,53,66,77,99,114,127,139,153,162,166,169,174,181,200]){
 for(const cargada of [true,false])for(const posesion of [true,false])for(const ayuda of [true,false]){
  const d=restore(structuredClone(base))
  if(!cargada)d.s.sacos.S2='corral'
  d.s.ramal=posesion
  const e=s<200?pasoLab.at(s):roads.find(v=>v[5]==='292662910')[2][0].slice()
  const m=s<200?pasoLab.at(s-(s%3===0?3.54:2.05)):offset(e,1.2,2.18)
  d.p=e.slice(); d.m=m.slice()
  d.ma=Math.atan2(e[0]-m[0],e[1]-m[1])
  d.yaw=s*.59-20
  const w=new World(d),antes=d.ma,yaw=d.yaw
  assert.equal(d.s.ramal,posesion)
  assert.equal(w.state.carga>0,cargada)
  const reunion=ayuda&&w.reunida(),visible=clear(e,m,.09,d.lab)
  const origen=cargada?m:e
  const mascara=[]
  for(let i=0;i<64;i++){
   const a=yaw+Math.PI+i*2.4,p=offset(origen,a,[2.05,1.54,2.22,1.88][i>>4])
   const libre=!wall(p,cargada?.3:.65,d.lab)&&clear(origen,p,.255,d.lab)&&!onStairs(p)
     &&!w.solid.some(item=>nearObstacle(p,item,.67))
   mascara.push(libre?'1':'0')
  }
  const r=w.act('descanso',ayuda?'pedirAyuda':'recuperar')
  if(reunion){
   assert(r.ok&&!r.recuperar&&!r.volverMula)
   assert.deepEqual(d.p,e)
   assert.deepEqual(d.m,m)
   sin++
  }else if(r.ok){
   assert.deepEqual(cargada?d.m:d.p,origen)
   assert(hueco(d.p,cuello(d.m,d.ma))>=.005)
   traslado++
  }else denegada++
  const linea=[+cargada,+posesion,+ayuda,+visible,+reunion,+r.ok,+onStairs(e),punto(e),punto(m),antes,yaw,
    punto(d.p),punto(d.m),d.ma,d.yaw]
  datos.push(linea.flat().map(v=>+v.toFixed(11)).join(' ')+' '+mascara.join(''))
 }
}
const destino=new URL('./auxilio.txt',import.meta.url)
const s=datos.length+'\n'+datos.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(destino,'utf8'),s)
else writeFileSync(destino,s)
console.log('111 OK  Socorro ·',sin,'peticiones sin traslado,',traslado,'reuniones,',denegada,'rechazos por espacio.')
