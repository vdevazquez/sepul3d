/** Secuencias libres de Los Fueros. La ruta técnica conserva su origen. */
import assert from 'node:assert/strict'
import {World,comienzo,spawn,C,restore,bearing} from '../PrototipoWeb/motor.js'
import {height,dist,wall,onStairs,main} from '../PrototipoWeb/geo.js'
import {previo,llegada,maxGrupos,gravedad} from '../PrototipoWeb/llegada.js'
import {fileURLToPath} from 'node:url'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
const path=s=>fileURLToPath(new URL(s,import.meta.url))
const dir=path('./Mision/LosFueros/')
const huella=x=>createHash('sha256').update(x).digest('hex')
const opt={metodo:'World sin render. Parte del arranque libre, sin trasladar ni esperar de forma instantánea. XY en metros locales, Z ortométrica menos 900 m.',origen:[437250,4572050,900],
   vias:[35913295,292739224],previo,origenMula:llegada.at(-previo),boca:main.at(0),C,archivos:{},series:[],pasos:0,recargas:0,vuelos_en_recarga:0}
for(const k of ['motor.js','llegada.js','geo.js','mision.js'])opt.archivos[k]=huella(readFileSync(path('../PrototipoWeb/'+k)))
const d0=comienzo()
assert.equal(d0.entry,0)
assert.deepEqual(llegada.at(0),main.at(0))
assert.equal(spawn().hilo,undefined)
assert.ok(dist(d0.m,main.at(0))>7)
for(let i=0;i<20;i++)assert.ok(dist(llegada.at(i),main.at(i))<1e-11)
const red=x=>+x.toFixed(5)
function ensayo({hz=60,lab=true,coches=false,arboles=true,grabar=false,captar=0,ignorar=true,correr=0}={}){
 let d=comienzo();d.lab=lab
 let w=new World(d),anterior=d.m,prev=0,n=0,primer=0,ultimo=0,anteriorGrano=null,soltado=false
 assert.ok(w.configure(coches,arboles))
 const s={hz,lab,coches,arboles,grabar,captar,correr,separacion:100,maxSalto:0,maxVelocidad:0,maxEje:0,pasos:0,
  sobreEscalon:0,pared:0,interacciones:[],marcas:[],recargas:0,desnivel:0}
 const control=()=>{w=new World(restore(JSON.parse(JSON.stringify(d))));d=w.data;assert.ok(w.configure(coches,arboles));s.recargas++;opt.recargas++;if(d.hilo.vuelo)opt.vuelos_en_recarga++}
 const guardar=()=>s.marcas.push([red(d.t),red(d.entry-d.hilo.resta),...d.m.map(red),red(height(d.m)),d.trail.length,d.s.ramal])
 guardar()
 const max=captar?captar+8:correr?17:47
 for(let k=0;k<Math.round(hz*max);k++){
  let u={}
  if(correr&&d.t<2.2)u={y:.7,run:correr>1}
  if(!ignorar&&!d.s.hechos.Grano&&w.nearby().includes('grano')){
   assert.ok(d.trail.length&&d.trail.includes(w.pos.grano))
   assert.ok(w.act('grano','rastro').ok)
   s.interacciones.push([red(d.t),'grano'])
  }
  if(captar&&d.t>=captar&&!n&&w.nearby().includes('mula')){
   assert.ok(w.act('mula','tomar').ok)
   n=d.trail.length+(d.hilo.vuelo?1:0)
   s.interacciones.push([red(d.t),'tomar']);guardar()
  }
  if(n&&d.t>captar+3.5&&!soltado){
   assert.equal(d.trail.length,n)
   assert.ok(w.act('mula','soltar').ok);soltado=true;s.interacciones.push([red(d.t),'soltar'])
  }
  if(n&&d.t>captar+1&&d.t<captar+2)u={x:-.46}
  const g=d.hilo.vuelo
  const entrada=d.entry>=0&&d.entry<20.5
  w.step(1/hz,u);s.pasos++;opt.pasos++
  const m=dist(anterior,d.m)
  s.maxSalto=Math.max(s.maxSalto,m)
  s.maxVelocidad=Math.max(s.maxVelocidad,m*hz)
  if(entrada)s.maxEje=Math.max(s.maxEje,llegada.near(d.m).d)
  s.separacion=Math.min(s.separacion,dist(d.p,d.m))
  if(d.t>0&&d.hilo.resta===0&&!s.cruce){s.cruce=red(d.t);guardar()}
  if(d.entry>=20.5&&!s.parada){s.parada=red(d.t);guardar()}
  if(w.nearby().includes('mula')){if(!primer)primer=red(d.t);ultimo=red(d.t)}
  s.desnivel+=height(d.m)-height(anterior)
  if(wall(d.m,C.radioMula,d.lab))s.pared++
  if(onStairs(d.m))s.sobreEscalon++
  assert.ok(dist(d.p,d.m)>C.radioElvira+C.radioMula-.001)
  assert.ok(m*hz<=(d.s.ramal?2.23:1.33))
  if(d.trail.length>prev){
   assert.ok(g&&d.t>=g.t+g.duracion&&d.t-g.t-g.duracion<1/hz+1e-8)
   const z=g.z-.5*gravedad*g.duracion**2
   assert.ok(Math.abs(z-height(d.trail.at(-1)))<.00001)
   assert.ok(!wall(d.trail.at(-1),.08,lab))
   if(anteriorGrano)assert.ok(dist(d.trail.at(-1),anteriorGrano)<1.46)
   anteriorGrano=d.trail.at(-1)
   prev=d.trail.length
  }
  if(k%hz===0&&k<24*hz)guardar()
  if(grabar&&k%23===3)control()
  anterior=d.m
 }
 s.cerca=[primer,ultimo];s.grupos=d.trail.length;s.ultimo=d.m;s.entry=d.entry
 s.huella=huella(JSON.stringify([d.m,d.ma,d.entry,d.hilo,d.trail,d.s.hechos,d.s.ramal]))
 guardar()
 assert.ok(!s.pared&&!s.sobreEscalon&&d.trail.length<=maxGrupos)
 if(captar){assert.ok(n&&soltado);assert.equal(s.grupos,n);assert.equal(d.entry,-1)}
 else if(!correr){
  assert.equal(s.grupos,34)
  assert.deepEqual(d.m,[31,-36.8]);assert.equal(d.entry,-1)
  assert.ok(s.cruce>5.4&&s.cruce<5.6&&s.parada<21.2)
 }
 if(!ignorar&&!correr)assert.equal(d.s.hechos.Grano,true)
 opt.series.push(s)
 return s
}
for(const cadencia of [60,30,120]){
 const base=ensayo({hz:cadencia})
 assert.equal(ensayo({hz:cadencia,grabar:true}).huella,base.huella)
}
for(const lab of [false,true])for(const coches of [false,true])for(const arboles of [false,true]){
 const ficha={lab,coches,arboles,ignorar:false,captar:8}
 const a=ensayo(ficha),b=ensayo({...ficha,grabar:true})
 assert.equal(a.huella,b.huella)
}
for(const captar of [6,7.9,8.6,9.2,10.1])ensayo({captar,grabar:true})
for(const correr of [1,2])ensayo({correr,grabar:true})
const p=comienzo()
for(const mala of [{...p,hilo:null},{...p,trail:Array(37).fill([12,-43])},{...p,trail:[[1,73]]},{...p,hilo:{resta:30,distancia:0}},{...p,hilo:{resta:0,distancia:0,vuelo:{}}}])
 assert.throws(()=>restore(mala))
opt.rechazos=5
console.log('Ensayos',opt.series.length,'pasos',opt.pasos,'recargas',opt.recargas,'en el aire',opt.vuelos_en_recarga,
 'mínimo',Math.min(...opt.series.map(s=>s.separacion)),'grupos',opt.series.map(s=>s.grupos))
if(process.argv.includes('--guardar')){
 mkdirSync(dir,{recursive:true})
 writeFileSync(dir+'Llegada.json',JSON.stringify(opt,null,2)+'\n')
}
