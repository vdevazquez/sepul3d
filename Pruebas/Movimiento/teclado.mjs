/** Control humano. El mismo teclado sobre la Plaza de España y la calle de la Barbacana.
 * No usa el tiempo de dibujo para medir la respuesta del cuerpo.
 * --raiz permite contrastar una entrega anterior restaurada.
 */
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
const arg=k=>process.argv.find(v=>v.startsWith('--'+k+'='))?.split('=')[1]
const raiz=arg('raiz')??fileURLToPath(new URL('../..',import.meta.url))
const web=n=>pathToFileURL(resolve(raiz,'PrototipoWeb',n))
const {World,spawn,C,angle,bearing,offset}=await import(web('motor.js'))
const {main,wall,dist,nearObstacle,height}=await import(web('geo.js'))
const firma=n=>createHash('sha256').update(readFileSync(web(n))).digest('hex')
const archivos=['motor.js','control.json','viraje.js','distancia.js','geo.js'].filter(n=>existsSync(web(n)))
const dt=1/60,rad=180/Math.PI
const vec=(yaw,v=1)=>[Math.sin(yaw)*v,Math.cos(yaw)*v]
const val=x=>+x.toFixed(5),max=(a,f)=>Math.max(0,...a.map(f)),suma=(a,f)=>a.reduce((s,n,i)=>s+f(n,i),0)
const primera=(a,test)=>{const i=a.findIndex(test);return i<0?null:val((i+1)*dt)}
const salida={protocolo:'World.step · 60 Hz · llegada de teclas en el primer paso · metros · segundos · grados',fuentes:Object.fromEntries(archivos.map(k=>[k,firma(k)])),ensayos:[]}
const nuevo=(p=[66,-24.25],yaw=0,a=yaw)=>{
 const d=Object.assign(spawn(),{p:p.slice(),a,yaw,entry:-1,lab:true})
 return new World(d)
}
function tomar(w,u,camara=false){
 const d=w.data,antes=d.p,raiz=d.a
 w.step(dt,u)
 const v=w.speed,distancia=dist(antes,d.p)
 const direccion=v>.0001?bearing(antes,d.p):d.a
 const error=Math.abs(angle(direccion-d.a))
 const at=camara?w.camera(dt):null
 const result={a:d.a,x:d.p[0],y:d.p[1],z:height(d.p),v,desliza:v*Math.max(0,-Math.cos(error)),direccion,error,
  paso:distancia,giro:angle(d.a-raiz)/dt,corte:!!wall(d.p,C.radioElvira-.0005,true)||w.fixed.some(o=>nearObstacle(d.p,o,C.radioElvira-.0005)),
  vista:at?[...at.position,at.z]:null,camaraEnMuro:!!at&&!!wall(at.position,.12,true,at.z)}
 for(const n of [v,distancia,d.a,...d.p])assert(Number.isFinite(n))
 return result
}
function secuencia(w,n,u,camara=false){
 return Array.from({length:n},(_,i)=>tomar(w,typeof u==='function'?u(i):u,camara))
}
const casos=[]
for(const run of [false,true])for(const avance of [false,true])for(const giro of [0,45,90,135,180,-135,-90,-45]){
 if(avance&&!giro)continue
 const w=nuevo([71,-28])
 const objetivo=giro/rad,[x,y]=vec(objetivo)
 if(avance)secuencia(w,run?65:37,{y:1,run})
 const inicio=w.data.p.slice()
 const serie=secuencia(w,run?105:65,{x,y,run},true)
 const fin=w.data.p.slice()
 const parada=secuencia(w,42,{},true)
 const velocidad=run?C.correr:C.andar
 const margen=Math.max(.15,velocidad*.35)
 const proyeccion=r=>(r.x-inicio[0])*x+(r.y-inicio[1])*y
 const avances=serie.map(r=>proyeccion(r))
 const frenada=primera(parada,q=>q.v<1e-4)
 const giros=serie.concat(parada).map(r=>r.giro)
 const registro={
   nombre:(run?'Correr':'Andar')+(avance?' en marcha ':' en reposo ')+giro,
   run,avance,giro,inicio,fin,
   primeraTraslacion:primera(serie,r=>proyeccion(r)>.002),
   actua:primera(serie,r=>r.paso>.0001||Math.abs(r.giro)>.05),
   medioGiro:primera(serie,r=>Math.abs(angle(r.a-objetivo))*rad<Math.abs(giro/2)+.01),
   alinea:primera(serie,r=>Math.abs(angle(r.a-objetivo))*rad<5),
   arranca:primera(serie,r=>r.v>=velocidad*.14&&Math.cos(r.direccion-objetivo)>.98),
   alcanza:primera(serie,r=>r.v>=velocidad-.0001&&Math.cos(r.direccion-objetivo)>.99999),
   alcanza_1_m_s:primera(serie,r=>r.v>=1&&Math.cos(r.direccion-objetivo)>.98),
   primeros_20_pasos_m:val(suma(serie.slice(0,20),r=>r.paso)),
   avance_20_pasos_m:val(avances[19]),
   desv_desde_1_m_s_grados:val(max(serie,r=>r.v>=1?r.error*rad:0)),
   derrape_m:val(suma(serie,r=>r.desliza)*dt),
   retroceso_m:val(Math.max(0,-Math.min(...avances))),
   deEspaldas_m:val(suma(serie,r=>r.error>Math.PI*.50?r.paso:0)),
   cruzada_m:val(suma(serie,r=>r.error>Math.PI*.25?r.paso:0)),
   desvio_grados:val(max(serie,r=>r.v>margen?r.error*rad:0)),
   giro_max_rad_s:val(max(serie,r=>Math.abs(r.giro))),
   salto_rad_s:val(max(giros,(g,i)=>Math.abs(g-(giros[i-1]??0)))),
   velocidad_max:val(max(serie,r=>r.v)),
   frenada,distancia_frenada:val(dist(fin,w.data.p)),
   cortes:serie.concat(parada).filter(r=>r.corte||r.camaraEnMuro).length
 }
 const nombre=(run?'R':'W')+(avance?'M':'Q')+(giro>=0?'+':'')+giro
 casos.push({nombre,registro,serie,parada})
 salida.ensayos.push(registro)
}
console.table(casos.filter(c=>c.registro.giro>=0).map(({nombre:n,registro:r})=>[n,r.cortes,r.alinea,r.arranca,r.alcanza,r.deEspaldas_m,r.retroceso_m,r.cruzada_m,r.giro_max_rad_s,r.salto_rad_s,r.distancia_frenada]))
if(arg('desglose'))writeFileSync(arg('desglose'),JSON.stringify(casos))
if(arg('registro'))writeFileSync(arg('registro'),JSON.stringify(salida,null,1)+'\n')
if(process.argv.includes('--exigir')){
  // Umbrales de jugabilidad de esta entrega. La traslación de un giro de
  // 180° desde reposo puede esperar a que el cuerpo acepte el nuevo apoyo.
  assert.equal(casos.length,30)
  for(const {nombre:n,registro:r,parada,serie} of casos){
    const limite=r.run?C.correr:C.andar
    assert.equal(r.cortes,0,n)
    assert.equal(r.actua,val(dt),n)
    assert(r.alinea>0&&r.alinea<=(r.run?.97:.72),n+' rumbo')
    assert(r.alcanza>0&&r.alcanza<=(r.run?1.52:.78),n+' avance')
    assert(r.frenada>0&&r.frenada<=(r.run?.56:.26),n+' freno')
    assert.equal(parada.at(-1).v,0,n)
    assert(r.distancia_frenada<=(r.run?1.08:.18),n)
    assert.equal(r.deEspaldas_m,0,n+' pasos de espaldas')
    assert(r.retroceso_m<=(r.run?1.09:.18),n+' inercia')
    assert(r.desv_desde_1_m_s_grados<30,n+' desvío de rumbo')
    assert(r.velocidad_max<=limite+.0001&&Math.abs(serie.at(-1).v-limite)<.001,n)
    assert(r.salto_rad_s<=.64&&r.giro_max_rad_s<=5.6,n+' aceleración angular')
  }
  console.log(casos.length,'cambios de dirección dentro del margen de prueba')
}
