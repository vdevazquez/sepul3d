// Reproduce cotas y movimientos sin editar los archivos que alimentan el prototipo.
import {parts,path,hill,trigo,wall,height,dist,nearObstacle,usarNube} from '../../../PrototipoWeb/geo.js'
import {World,spawn,bearing,C} from '../../../PrototipoWeb/motor.js'
import datos from './Control.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const leer = t=>readFileSync(new URL(t,import.meta.url))
const sha = t=>createHash('sha256').update(leer(t)).digest('hex')
const n4 = x=>+x.toFixed(4)
function csv(t){
 const [cab,...filas]=leer(t).toString('utf8').trim().split(/\r?\n/)
 const claves=cab.split(';')
 return filas.map(linea=>Object.fromEntries(linea.split(';').map((x,i)=>[claves[i],Number.isNaN(+x)?x:+x])))
}
const firma = Object.fromEntries([
 '../../Nube/suelo2025.json','../../../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json',
 '../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json','../../Geometria/objetos_pnoa.json',
 '../../Referencias/mobiliario_trigo.json','../../Geometria/control_pie_carcel.json',
 '../../../PrototipoWeb/geo.js','../../../PrototipoWeb/motor.js','../../../PrototipoWeb/control.json',
 '../../../PrototipoWeb/lugares.json','../../../PrototipoWeb/borde.js'
].map(r=>[r.split('/').pop(),sha(r)]))
assert(usarNube)
assert.equal(firma['suelo2025.json'],datos.sha256_suelo)
assert.equal(firma['Volumenes_Catastro.json'],datos.sha256_huellas)
assert.equal(firma['Calles_OSM.json'],datos.sha256_ejes)
assert.equal(firma['mobiliario_trigo.json'],datos.sha256_mobiliario)
assert.equal(firma['control_pie_carcel.json'],datos.sha256_carcel)
const frentes=csv('Frentes.csv')
const perfil=csv('Contacto_0530.csv')
const aristas=new Map(csv('../../Geometria/Tramos_DGC.csv').map(f=>[f.id,f]))
function linea(id){
 const [i,j,k]=id.slice(1).split('-').map(Number)
 const an=parts[i][1][j],a=an[k],b=an[(k+1)%an.length]
 const r=aristas.get(id)
 assert.deepEqual([...a,...b],[r.local_X0,r.local_Y0,r.local_X1,r.local_Y1])
 const l=dist(a,b),u=(b[0]-a[0])/l,v=(b[1]-a[1])/l
 const area=an.reduce((t,[x,y],i)=>{const [w,z]=an[(i+1)%an.length];return t+x*z-y*w},0)
 const signo=Math.sign(area)
 return {
   l,at:(s,m=0)=>[a[0]+s*u+m*v*signo,a[1]+s*v-m*u*signo],
   s:p=>(p[0]-a[0])*u+(p[1]-a[1])*v
 }
}
let delta=0,comparadas=0
function cerca(x,y){
 const error=Math.abs(x-y)
 assert(error<=.000051, x+' frente a '+y)
 delta=Math.max(delta,error)
 comparadas++
}
for(const f of frentes){
 const g=linea(f.id)
 const z=[],dh=[],saltos=[]
 for(let i=0;i<f.n;i++){
   const s=f.d_desde_m+.01*i
   const cota=height(g.at(s))+900
   if(z.length)saltos.push(Math.abs(cota-z.at(-1)))
   z.push(cota)
   dh.push(height(g.at(s,.275))+900-cota)
 }
 cerca(f.d_hasta_m,f.d_desde_m+.01*(f.n-1))
 cerca(f.z_min_m,Math.min(...z))
 cerca(f.z_max_m,Math.max(...z))
 cerca(f.salto_max_por_cm_m,Math.max(...saltos))
 cerca(f.delta_exterior_fachada_m,dh.reduce((x,y)=>Math.abs(x)>Math.abs(y)?x:y))
}
for(const zona of ['Subida','Trigo']){
 const a=frentes.filter(f=>f.zona===zona)
 assert.equal(a.length,datos[zona].fragmentos)
 assert.equal(a.reduce((n,f)=>n+f.n,0),datos[zona].muestras_frente)
 assert.equal(csv(zona+'_sin_apoyo.csv').length,Math.round(datos[zona].area_d_mayor_150_m2*100))
}
const g=linea(datos.contacto_0530.tramo)
let extremo=0
for(let i=0;i<perfil.length;i++){
 const p=perfil[i],d=Math.min(i*.01,g.l)
 cerca(p.d_m,d)
 cerca(p.x,g.at(d)[0]);cerca(p.y,g.at(d)[1])
 for(const mm of [0,50,100,275,500])cerca(p['a_'+mm+'mm'],height(g.at(d,mm*.001))+900)
 extremo=Math.max(extremo,Math.abs(height(g.at(d,.5))-height(g.at(d))))
}
cerca(extremo,datos.contacto_0530.diferencia_m)
const result={
 node:process.version,sha256:firma,fragmentos:frentes.length,
 muestras_frentes:frentes.reduce((n,f)=>n+f.n,0),muestras_contacto_0530:perfil.length,
 cotas_contacto_0530:perfil.length*5,comparaciones_numericas:comparadas,
 diferencia_max_por_redondeo_m:+delta.toFixed(8),frecuencia_Hz:C.simulacionHz,
 radio_capsula_m:C.radioElvira,ejes:[],pruebas_laterales_0530:[]
}
const dt=1/C.simulacionHz
function iniciar(p,hasta,ramal=false){
 const a=spawn()
 a.lab=true;a.entry=-1;a.p=p;a.a=a.yaw=bearing(p,hasta)
 if(ramal)a.s.ramal=true
 const w=new World(a)
 assert(w.configure(true,true))
 w.updateNPCs()
 return w
}
const lagunas=csv('Lagunas.csv')
for(const [zona,eje] of [['Subida',hill],['Trigo',path(trigo)]]){
 const focos=lagunas.filter(q=>q.zona===zona).map(({x,y})=>[x,y])
 for(const dir of [1,-1]){
   const ramal=zona==='Trigo'&&dir===1
   const p=dir<0?eje.at(eje.length-.3):ramal?eje.at(2.16):[21.21,1.8867]
   const w=iniciar(p,eje.at(dir===1?2:eje.length-2),ramal)
   w.startWalk(eje,dir)
   let n=0,dh=0,dv=0,d530=Infinity,dc=Infinity,ph=height(p),dl=Infinity
   while(w.follow&&n<7200){
     w.step(dt)
     n++
     const b=w.data.p,c=w.camera(dt),z=height(b)
     dh=Math.max(dh,Math.abs(z-ph));ph=z
     dv=Math.max(dv,eje.near(b).d)
     dc=Math.min(dc,c.z-height(c.position))
     if(zona==='Subida')d530=Math.min(d530,dist(b,datos.contacto_0530.xy_local))
     for(const pt of focos)dl=Math.min(dl,dist(b,pt))
   }
   assert.equal(w.info,'Fin del recorrido.')
   assert(dc>0)
   result.ejes.push({
     zona,sentido:dir,ramal,pasos:n,segundos:n4(n*dt),fin:w.info,
     s_inicio_m:n4(eje.near(p).m),s_fin_m:n4(eje.near(w.data.p).m),
     max_delta_z_por_paso_m:n4(dh),max_desvio_eje_m:n4(dv),min_altura_camara_sobre_suelo_m:n4(dc),
     min_distancia_al_centro_de_una_laguna_m:n4(dl),
     ...(zona==='Subida'?{min_distancia_muesca_m:n4(d530)}:{})
   })
 }
}
// Distancias desde el centro de la cápsula al tramo DGC. Arranque desde reposo.
// Se reproducen las entradas de teclado. La línea de cada ensayo es recta.
for(const m of [.2751,.3,.35,.4,.45,.5,.75])for(const run of [false,true])for(const dir of [1,-1]){
 const desde=dir===1?3:5.25,hasta=dir===1?5.25:3
 const w=iniciar(g.at(desde,m),g.at(hasta,m))
 let n=0,inmovil=0,s=desde,z=height(w.data.p),dh=0
 while(n<200&&inmovil<15&&(hasta-s)*dir>0){
   w.step(dt,{y:1,run})
   n++
   const p=w.data.p
   const h=height(p)
   s=g.s(p)
   dh=Math.max(dh,Math.abs(h-z))
   z=h
   inmovil=w.speed<.0001?inmovil+1:0
 }
 const fin=(hasta-s)*dir<=0
 assert(fin||inmovil===15)
 let freno=null
 if(!fin){
   const b=[w.data.p[0]+w.vel[0]*dt,w.data.p[1]+w.vel[1]*dt]
   // Rechazo de paso por el umbral vertical de move. Ninguna colisión en planta.
   assert(!wall(b,C.radioElvira,true))
   assert(!w.solid.some(o=>nearObstacle(b,o,C.radioElvira)))
   const dz=Math.abs(height(b)-z)
   const limite=Math.max(.09,dist(w.data.p,b)*1.15)
   assert(dz>limite)
   freno={paso_horizontal_m:n4(dist(w.data.p,b)),delta_z_propuesto_m:n4(dz),umbral_m:n4(limite)}
 }
 result.pruebas_laterales_0530.push({
   distancia_m:m,modo:run?'carrera':'marcha',sentido:dir,pasos:n,
   completado:fin,d_final_m:n4(s),max_delta_z_aceptado_por_paso_m:n4(dh),freno
 })
}
const laterales=result.pruebas_laterales_0530
result.bloqueos_0530={marcha:laterales.filter(t=>!t.completado&&t.modo==='marcha').length,
 carrera:laterales.filter(t=>!t.completado&&t.modo==='carrera').length}
writeFileSync(new URL('Prueba_web.json',import.meta.url),JSON.stringify(result,null,2)+'\n')
console.log(result.ejes,result.bloqueos_0530,comparadas,delta)
