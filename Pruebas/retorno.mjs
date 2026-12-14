import {World,spawn,C,bearing} from '../PrototipoWeb/motor.js'
import {cuello,hueco} from '../PrototipoWeb/contactoMula.js'
import {pasoLab as L,centros,wall,dist,places,nearObstacle,clear,height,clamp,bajoArco,techoPaso} from '../PrototipoWeb/geo.js'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
const estado=JSON.parse(readFileSync(new URL('Mision/Partidas/05_Camino_del_Trigo.json',import.meta.url)))
const tabla=new URL('Web/retorno.json',import.meta.url)
const hash=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
function probar(Motor,ambas=false){
const stats=[]
for(const suave of ambas?[false,true]:[false])for(let direction of [1,-1])for(let t of [0,1,2])for(let hz of [30,60,120]){
 const d=structuredClone(estado)
 if(t===0)d.s.sacos.S2='corral'
 if(t===2)d.s.sacos.S1='mula'
 d.lab=true;d.entry=-1;d.t=0;d.s.ramal=true;delete d.paseo;delete d.rondaLope
 const origen=direction>0?154:181.5
 d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+direction*2))
 // La pendiente descendente adelanta la cabeza respecto al pivote.
 d.m=L.at(origen-direction*(direction>0?1.8:1.9));d.ma=d.yaw
 const salida=hueco(d.p,cuello(d.m,d.ma))
 assert(salida>0,'Solape en el instante de la colocación')
 const w=new Motor(d)
 w.startWalk(L,direction,1.65,direction>0?182:154)
 const r={direction,t,hz,suave,min:99,lugar:0,n:0,rienda:0,senDesvio:0,distancia:99,ojo:99,techo:99,choques:0,oculta:0}
 for(let i=0;i<30*hz;i++){
  const m=L.near(d.p).m,yaw=d.yaw
  w.step(1/hz)
  const a=w.camera(1/hz,false,suave)
  if(m>161&&m<177){
    const radio=dist(d.m,a.position)
    if(radio<1.28)r.oculta++
    r.ojo=Math.min(r.ojo,radio)
    if(bajoArco(a.position))r.techo=Math.min(r.techo,techoPaso-a.z)
    if(wall(a.position,.125,true,a.z)||a.z<height(a.position)+.12||bajoArco(a.position)&&a.z>techoPaso-.12)r.choques++
    const c=wall(d.m,1.2,true)
    if(c?.id===591){
     const u=c.d-C.radioMula
     if(u<r.min){r.min=u;r.lugar=m}
     if(u<.055)r.n++
     r.senDesvio=Math.max(r.senDesvio,Math.abs(Math.sin(d.ma-bearing(...centros))))
     r.rienda=Math.max(r.rienda,dist(d.p,d.m))
     r.distancia=Math.min(r.distancia,dist(d.p,d.m))
    }
  }
  if(!w.follow){r.fin=+m.toFixed(2);break}
 }
 stats.push(Object.fromEntries(Object.entries({...r,salida}).map(([k,v])=>[k,typeof v==='number'?+v.toFixed(4):v])))
}
return stats
}
const base=process.env.MOTOR_ANTERIOR
const anterior=base?{sha256:hash(base.replace('.mjs','.js')),pruebas:probar((await import(base)).World)}:JSON.parse(readFileSync(tabla)).anterior
const antes=process.env.MOTOR_CAMARA
const camaraAnterior=antes?{sha256:hash(antes.replace('.mjs','.js')),pruebas:probar((await import(antes)).World)}:JSON.parse(readFileSync(tabla)).camaraAnterior
const pruebas=probar(World,true)
console.table(pruebas)
for(const v of pruebas){
 assert(v.fin&&Math.abs(v.fin-(v.direction>0?182:154))<.13)
 assert(v.min>.285&&v.n===0,'Resguardo mínimo del radio de la mula')
 assert(v.oculta===0&&v.ojo>1.3&&v.choques===0&&v.techo<10)
 assert(v.rienda<2.32&&v.distancia>1.8)
}
const informe={metodo:'Ida y vuelta con el estado 05 trasladado para la prueba. Se modifica la carga solo en los casos 0 y 2. Planta de la zona de paso, PK 161 a 177, a tres frecuencias. Se repiten los ensayos actuales con movimiento reducido. Holgura del disco de radio 0,57 m, no de la animación.',leyenda:{suave:'movimiento reducido',t:'sacos',min:'holgura de la mula a las jambas en m',lugar:'PK de Elvira en el mínimo',n:'muestras a menos de 5,5 cm',rienda:'separación máxima entre centros, m',senDesvio:'seno del desvío de rumbo respecto al vano, adimensional',distancia:'separación mínima entre centros, m',fin:'PK al parar',ojo:'distancia mínima en planta entre cámara y centro de la mula, m',techo:'holgura del ojo al dintel de ensayo, m',oculta:'muestras dentro del radio de ocultación de 1,28 m',choques:'muestras en contacto con suelo, lateral o techo'},anterior,camaraAnterior,actual:hash(new URL('../PrototipoWeb/motor.js',import.meta.url)),pruebas}
if(process.argv.includes('--guardar'))writeFileSync(tabla,JSON.stringify(informe,null,2)+'\n')
