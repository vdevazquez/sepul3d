// Verifica las marcas de apoyo que recibe la síntesis, sin atribuirles latencia de hardware.
import assert from 'node:assert/strict'
import {World} from '../PrototipoWeb/motor.js'
import {pisadas} from '../PrototipoWeb/pisadas.js'
import {persona,mula} from '../PrototipoWeb/figuras.js'
import {main,hill,arranqueSubida,dist,onStairs,height} from '../PrototipoWeb/geo.js'
import {sobreAdoquin} from '../PrototipoWeb/firme.js'
import {Sound} from '../PrototipoWeb/sonido.js'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
const ficheros=['motor','viraje','pisadas','sonido','figuras','locomocion','escena','juego']
const informes={metodo:'Integración a 60 Hz en ambos recorridos. Al pasar de un vuelo de al menos 12 mm a su primer contacto con el suelo se dispara una sola pisada. El timbre cambia con el firme. Se cotejan las llamadas de síntesis sin sintetizar o medir la latencia del altavoz.',sha256:Object.fromEntries(ficheros.map(k=>[k,createHash('sha256').update(readFileSync(new URL('../PrototipoWeb/'+k+'.js',import.meta.url))).digest('hex')]))}
const dest=new URL('Sonido/',import.meta.url)
if(process.argv.includes('--guardar'))mkdirSync(dest,{recursive:true})
const clase=(p)=>onStairs(p)||sobreAdoquin(p)
const dato=v=>+v.toFixed(5)
for(const [kind,line] of [['ruta',main],['subida',hill]]){
 const w=new World(),d=w.data,animales={elvira:persona('elvira'),mula:mula()},apoyo=pisadas(animales)
 const audio=new Sound(),nulo={setTargetAtTime(){}},mock={f:{frequency:nulo},g:{gain:nulo}}
 Object.assign(audio,{c:{state:'running',currentTime:0},air:mock,leaves:mock,echoVol:{gain:nulo},noise(){},tone(){}})
 d.lab=true
 if(line===hill){d.entry=-1;d.p=arranqueSubida.slice();d.a=d.yaw=-1.145}
 else{d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
 assert(w.configure(false,true))
 w.updateNPCs();w.startWalk(line)
 const anterior={elvira:[],mula:[]},antes={elvira:0,mula:0},eventos={elvira:[],mula:[]}
 const alturas=new WeakMap()
 let muestras=0,proximo=0
 for(let i=0;i<12000;i++){
  if(line===main&&[55,2820].includes(i))assert(w.act('mula',i===55?'tomar':'soltar').ok)
  const input=line===main&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{}
  w.step(1/60,input)
  w.camera(1/60)
  const q=apoyo.avanzar(w),pasos=audio.seq,cascos=audio.cascos,r=dist(d.p,d.m),piedra=clase(d.p)
  audio.c.currentTime=i/60
  audio.tick(1/60,d.t,height(d.p),w.speed,w.ms,r,0,false,piedra,20,q)
  assert.equal(audio.seq-pasos,q.elvira.length)
  assert.equal(audio.cascos-cascos,r>=28?0:q.mula.length)
  antes.elvira+=w.speed/60/(w.speed>2?.97:piedra?.44:.68)
  antes.mula+=w.ms/60/.47
  for(const [id,obj] of Object.entries(animales)){
   if(antes[id]>=1&&(id==='elvira'||r<28)){
    anterior[id].push(i+1);antes[id]%=1
   }
   if(id==='mula'&&r>=28)continue
   for(const [numero,pie] of obj.userData.apoyos.entries()){
    // El talón puede estar levantado mientras la punta sigue en contacto.
    const u=pie.userData,ant=alturas.get(pie)??0,v=u.despeje??u.vuelo??0
    if(q[id].includes(numero)){
     assert(v<=1e-6&&ant>1e-6&&!u.cambioForzado)
     eventos[id].push([i+1,numero,dato(d.t),dato(line.near(d.p).m),dato(ant),piedra?1:0])
    }
    alturas.set(pie,v)
   }
  }
  muestras++
  if(!w.follow){
    assert.equal(w.info,'Fin del recorrido.')
    if(line===hill&&line.near(d.p).m>90)w.startWalk(line,-1)
    else break
  }
 }
 const resumen={muestras,segundos:dato(d.t),pasos:audio.seq,cascos:audio.cascos}
 assert.equal(audio.seq,eventos.elvira.length);assert.equal(audio.cascos,eventos.mula.length)
 for(const id of ['elvira','mula']){
  const n=eventos[id].length,limite=id==='elvira'?30:65
  if(n===0){assert(id==='mula'&&kind==='subida');continue}
  const dt=anterior[id].map(i=>Math.min(...eventos[id].map(([t])=>Math.abs(t-i)))).sort((a,b)=>a-b)
  const separacion=eventos[id].slice(1).map(([v],i)=>v-eventos[id][i][0])
  resumen[id]={apoyos:n,anterior:anterior[id].length,
   medianaAnterior_ms:dato(1000/60*dt[dt.length>>1]),p95Anterior_ms:dato(1000/60*dt[Math.ceil(dt.length*.95)-1]),
   anteriorAMasDe50_ms:dt.filter(q=>q>3).length,actualAMasDe50_ms:0,
   paradaMinima_s:dato(Math.min(...separacion)/60),paradaMaxima_s:dato(Math.max(...separacion)/60)}
  if(id==='elvira')assert(n>190&&Math.min(...separacion)>=2)
 }
 console.log(kind,resumen)
 informes[kind]={resumen,columnas:['tick','pie','s','pk','vuelo_en_tick_previo_m','piedra_puesto_elvira'],eventos,anterior}
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Pisadas.json',dest),JSON.stringify(informes,null,1)+'\n')
