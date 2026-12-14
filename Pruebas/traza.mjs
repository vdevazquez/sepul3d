import assert from 'node:assert/strict'
import {World} from '../PrototipoWeb/motor.js'
import {main,hill,arranqueSubida,wall,dist,height} from '../PrototipoWeb/geo.js'
import {writeFileSync,mkdirSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
const report={}
const margen=(p)=>wall(p,1,true)?.d-.275
report.arranque={eje:hill.at(0),pruebaAnterior:[20.94,2.156],referenciaVigente:arranqueSubida,
 holgura_eje:margen(hill.at(0)),holgura_anterior:margen([20.94,2.156]),holgura_actual:margen(arranqueSubida),
 nota:'Cambia el punto inicial del ensayo al incorporar salientes del Teatro. El trazado y los vértices de calle se mantienen.'}
assert(report.arranque.holgura_actual>0)
const dest=new URL('Web/',import.meta.url)
mkdirSync(dest,{recursive:true})
for(const [kind,line] of [['ruta',main],['subida',hill]]){
 const w=new World(),d=w.data,events=[],rows=[],summary={}
 d.lab=true
 if(line===hill){d.entry=-1;d.p=arranqueSubida.slice();d.a=d.yaw=-1.145}
 else{d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
 if(!w.configure(false,true))throw Error("Solape inicial de mobiliario")
 w.updateNPCs()
 w.startWalk(line)
 for(let i=0;i<12000;i++){
  if(line===main&&[55,2820].includes(i))events.push([d.t,w.act('mula',i===55?'tomar':'soltar')])
  const input=line===main&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{}
  w.step(1/60,input)
  let v=w.camera(1/60),r=line.near(d.p)
  rows.push([d.t,r.m,r.d,...d.p,height(d.p),w.speed,d.a,d.yaw,...v.position,v.z,v.arm,d.s.ramal?1:0,dist(d.p,d.m),w.ms,wall(d.p,.2745,d.lab)?1:0,wall(v.position,.12,d.lab,v.z)?1:0,wall(v.position,.12,d.lab)?1:0])
  if(!w.follow){
    events.push([d.t,r.m,w.info])
    if(line===hill&&r.m>90)w.startWalk(line,-1)
    else break
  }
 }
 const max=k=>Math.max(...rows.map(q=>q[k])),min=k=>Math.min(...rows.map(q=>q[k]))
 let jerk=rows.slice(1).map((q,i)=>Math.hypot(...q.slice(9,12).map((a,j)=>a-rows[i][j+9])))
 const top=Math.max(...jerk)
 const close=rows.filter(q=>q[12]<.5)
 report[kind]={events,pkFinal:rows.at(-1)[1],frames:rows.length,maxDeviation:max(2),minArm:min(12),closeFrames:close.length,firstClose:close[0]?.[0],lastClose:close.at(-1)?.[0],maxChange:top,tMax:rows[jerk.indexOf(top)][0],maxSpeed:max(6),playerHits:max(16),cameraHits:max(17),cameraHitsPlan:rows.filter(r=>r[18]).length,azogue:rows.filter(q=>q[0]>105&&q[0]<107.5).reduce((a,q)=>Math.min(a,q[12]),100)}
 assert(events.at(-1)[2]==='Fin del recorrido.'&&Math.abs(rows.at(-1)[1]-(line===main?line.length:0))<.12)
 assert(!max(16)&&!max(17)&&close.length===0)
 if(line===main)assert(events[0][1].ok&&events[1][1].ok)
 const csv='s;pk;desvio;E;N;Z;v;rumbo;mirada;cam_E;cam_N;cam_Z;brazo;ramal;dist_mula;v_mula;choque_avatar;choque_camara;solape_camara_XY\n'+rows.map(q=>q.map(v=>v.toFixed(5)).join(';')).join('\n')
 if(!process.argv.includes('--sin-escribir'))writeFileSync(new URL(kind+'.csv.gz',dest),gzipSync(csv))
}
if(!process.argv.includes('--sin-escribir'))writeFileSync(new URL('traza.json',dest),JSON.stringify(report,null,2))
console.log(report)
