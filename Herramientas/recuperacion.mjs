/** Plano de salvamento. Z de la malla de contacto, no del polígono en planta. */
import {parts,hill,dist,height} from '../PrototipoWeb/geo.js'
import {C} from '../PrototipoWeb/motor.js'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const path=f=>new URL('../'+f,import.meta.url),texto=f=>readFileSync(path(f),'utf8')
const sha=data=>createHash('sha256').update(data).digest('hex')
const r=JSON.parse(texto('Arte/Subida/Frentes/Bordes/Recinto.json'))
const respaldo=texto('Pruebas/UE/rescates.txt'),informe=JSON.parse(texto('Pruebas/Web/recinto.json'))
assert.equal(informe.errores.length,0)
const series={p:[],m:[],ramal:[],pendiente:[]}
const punto=(x,y)=>[x,y,Math.round((900+height([x,y]))*1e4)/1e4]
for(const [i,row] of respaldo.trim().split('\n').entries()){
 const [id,...arr]=row.split(' '),t=arr.map(Number)
 assert.equal(t.length,8)
 const elvira=id==='m'?null:[punto(t[0],t[1]),punto(t[4],t[5])]
 const mula=id==='m'||id==='ramal'?[punto(t[2],t[3]),punto(t[6],t[7])]:null
 const d=[elvira,mula].filter(Boolean).map(a=>dist(...a))
 series[id].push([i+1,elvira,mula,Math.max(...d)])
}
for(const [k,v]of Object.entries(series)){
 const n=informe.serie[k]
 assert.equal(v.length,n.correctos)
 assert(Math.abs(n.traslacion_max_m-Math.max(...v.map(q=>q[3])))<1e-6)
 v.sort((a,b)=>b[3]-a[3]||a[0]-b[0])
}
const rangos=hill.points??hill.pts??Array.from({length:Math.ceil(hill.length*2)+1},(_,i)=>hill.at(i*.5))
const datos={series,eje:rangos,edificios:parts.map((p,i)=>[i,p[1]]).filter(([i,pp])=>pp.flat().some(([x,y])=>x>-97&&x<39&&y>-10&&y<53)),
 muro:r.cierre_bruto,interior:r.bolsa_segregada,fx:r.frente_exterior,radio:[C.radioElvira,C.radioMula],
 origen:r.origen_local_m,credito:r.fuente,version:informe.plano,control:sha(respaldo)}
const html=texto('Herramientas/recuperacion.html.in').replace('/*DATOS*/',()=>JSON.stringify(datos))
const dest=path('Pruebas/Web/Recuperacion.html')
writeFileSync(dest,html)
console.log(dest.pathname,Buffer.byteLength(html),sha(html))
