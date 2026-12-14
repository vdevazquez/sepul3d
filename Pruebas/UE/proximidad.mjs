// Referencia de giro y encuadre del laboratorio. No se crea una partida.
// Las posiciones hipotéticas de la mula fuerzan los límites de la función
// de encuadre y no representan recorridos legalmente transitables.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {World,spawn,bearing,angle} from '../../PrototipoWeb/motor.js'
import {pasoLab} from '../../PrototipoWeb/geo.js'

const salida=new URL('./proximidad.txt',import.meta.url)
const lineas=['# EN_local_m EN_mula_m rumbo_rad destino_rad hz ramal vista_inicial presencia avance_inicial avance_2 giro_rad']
const mundo=new World(spawn())
const d=mundo.data
d.entry=-1
let parcial=0,cambios=0
for(const pk of [26,88,145,151,154]){
 const p=pasoLab.at(pk)
 const previo=pasoLab.near(p)
 const objetivo=bearing(p,pasoLab.at(previo.m+3))
 for (const delta of [-2.7,-.05,.17,2.4])
 for (const [f,l] of [[.83,0],[.95,.25],[1.28,-1.47],[1.82,.12],[2,-.4],[2.43,1.63],[3.3,-1.99],[4.9,.9],[5.49,0]]){
  const previoGiro=objetivo-delta,cs=Math.cos(previoGiro),sn=Math.sin(previoGiro)
  const m=[p[0]-f*sn+l*cs,p[1]-f*cs-l*sn]
  d.t=0; d.p=p.slice(); d.m=m.slice(); d.yaw=previoGiro; d.s.ramal=false
  mundo.camLead=0; mundo.side=0; mundo.camera(1/60)
  const presencia=mundo.camLead
  if(presencia>0 && presencia<1)parcial++
  for (const hz of [30,60,120])
  for (const ramal of [false,true])
  for (const inicio of [false,true]){
   d.p=p.slice();d.m=m.slice();d.yaw=previoGiro;d.s.ramal=ramal
   d.a=previoGiro;d.t=inicio?0:1;d.trail=[];d.entry=-1
   mundo.stop();mundo.startWalk(pasoLab)
   mundo.vistaIniciada=!inicio
   const avanceInicial=inicio?0:.43
   mundo.camLead=avanceInicial;mundo.side=inicio?0:.26
   mundo.camera(1/hz)
   const avance=mundo.camLead
   mundo.step(1/hz)
   const giro=angle(d.yaw-previoGiro)
   if(Math.abs(giro)+1.e-7<Math.min(2.3/hz,Math.abs(delta)))cambios++
   lineas.push([...p,...m,previoGiro,objetivo,hz,+ramal,+inicio,presencia,avanceInicial,avance,giro].map(x=>Number(x.toFixed(12))).join(' '))
  }
 }
}
assert(parcial>0&&cambios>0)
const texto=lineas.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(salida,'utf8').replaceAll('\r\n','\n'),texto)
else writeFileSync(salida,texto)
console.log('   Cámara de la mula · '+(lineas.length-1)+' casos desde el módulo web, '+cambios+' giros ralentizados.')
