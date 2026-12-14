// Repetir la simulación del vídeo sin WebGL. El eje −Z local apunta hacia delante.
// Uso: node marcha.mjs carpeta_del_proyecto Ruta.json mediciones.json
import {existsSync,readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const [proyecto,referencia,destino,opcion]=process.argv.slice(2)
if(opcion&&opcion!=='--otra-camara')throw Error('Opción desconocida')
if(!destino)throw Error('Indica la raíz, el informe de Ruta y el destino del análisis')
const ref=JSON.parse(readFileSync(referencia))
const leer=f=>readFileSync(resolve(proyecto,f))
const sha=f=>createHash('sha256').update(leer(f)).digest('hex')
const juego=f=>import(pathToFileURL(resolve(proyecto,'PrototipoWeb',f)).href)
const {World}=await juego('motor.js'),{main}=await juego('geo.js')
const {persona,mula,sueloVisual}=await juego('figuras.js'),{pisadas,situar}=await juego('pisadas.js')
const {actualizarRamal}=await juego('ramal.js')
const escena=leer('PrototipoWeb/escena.js').toString()
const conActuacion=escena.includes('prepararActores(')&&existsSync(resolve(proyecto,'PrototipoWeb/actuacion.js'))
const actuacion=conActuacion?await juego('actuacion.js'):null
const cuadros=[]
const actor=persona('elvira'),montura=mula(),pasos=pisadas({elvira:actor,mula:montura})
const w=new World(),d=w.data,medidas=[]
const stage={nodes:{elvira:actor,mula:montura},cam:{position:actor.position.clone()},
  opt:{eye:false,gentle:false},cord:Array.from({length:10},()=>new actor.constructor()),resize(){}}
function dibujar(dt){
 const view=stage.view=w.camera(dt,false,false)
 stage.cam.position.set(view.position[0],view.z,-view.position[1])
 stage.sueloElvira=pasos.vigente(w,'elvira',d.p,d.a,w.speed,0)
 if(!stage.sueloElvira){
  stage.sueloElvira=situar(actor,d.p,d.a)
  actor.userData.animate(d.t,w.speed,0,d.s.ramal,stage.sueloElvira)
 }
 const dentro=(p,q,r)=>Math.hypot(p[0]-q[0],p[1]-q[1])<r
 const cerca=dentro(d.p,d.m,43)
 if(cerca&&!pasos.vigente(w,'mula',d.m,d.ma,w.ms,w.state.carga)){
  montura.userData.animate(d.t,w.ms,w.state.carga,d.s.ramal,situar(montura,d.m,d.ma),d.s.sacos)
 }
 actor.visible=!view.shoulder
 montura.visible=cerca&&(!dentro(view.position,d.m,1.28)||view.z-sueloVisual(d.m)>=2.12)
 actualizarRamal(stage,w,sueloVisual)
 const restaurar=actuacion?.prepararActores(stage,w,{dialogo:null,reloj:d.t})
 try{return circuito()}finally{restaurar?.()}
}
const [iz,de]=actor.userData.palmas
const [pi,pd]=actor.userData.apoyos
const cabeza=actor.getObjectByName('Cabeza y tocado')
const tronco=cabeza.parent
const v=actor.position.clone()
const local=o=>actor.worldToLocal(o.getWorldPosition(v)).toArray()
const mm=value=>Math.round(value*1e4)/10
function circuito(){
 actor.updateMatrixWorld(true)
 const partes=[iz,de,pi,pd,iz.parent.parent,de.parent.parent,tronco,cabeza].map(local)
 const [mi,md,bi,bd,hi,hd,c,h]=partes
 // Distancias longitudinales derecha menos izquierda, positivas si adelanta la derecha.
 const ventaja=(i,d)=>mm(i[2]-d[2])
 const n=Math.round(w.data.t*60)
 return [n,n/2,+w.speed.toFixed(5),+d.s.ramal,ventaja(mi,md),ventaja(bi,bd),ventaja(hi,hd),
  mm(c[0]),mm(c[1]),mm(h[0]),mm(h[1]),mm(pi.userData.vuelo),mm(pd.userData.vuelo),mm(mi[2]),mm(md[2])]
}
dibujar(1/60)
globalThis.window=globalThis
globalThis.game={main,w,opt:stage.opt,stage,applyLayers(){w.configure(false,true)},tick(dt,u){
 w.configure(false,true)
 w.step(dt,u)
 pasos.avanzar(w)
 medidas.push(circuito())
},draw(){if(cuadros.length<ref.cuadros)cuadros.push(dibujar(0))}}
for(const f of ['maniobra.js','balcon.js','reproducir.js']){
 assert.equal(sha('Pruebas/'+f),ref.fuentes_sha256[f])
 Function('return ('+leer('Pruebas/'+f).toString()+'\n)')()({kind:'ruta'})
}
advance(0)
for(let f=1;f<ref.cuadros;f++)advance(f*2)
assert.equal(cuadros.length,ref.cuadros)
assert.equal(advance(ref.pasos).i,ref.pasos)
assert.equal(cuadros.length,ref.cuadros)
actuacion?.liberarActores(stage)
const maximo=(arr,fn)=>Math.max(...arr.map(fn))
const desviaciones=Object.fromEntries(ref.campos_muestras.map((c,j)=>[c,maximo(metrics,(m,i)=>Math.abs(+m[j]-ref.muestras[i][j]))]))
const diferencia=Math.max(...Object.values(desviaciones))
const sinCamara=Math.max(...Object.entries(desviaciones).filter(([k])=>!['brazo','zCamara'].includes(k)).map(([,v])=>v))
const conteo=(arr,fn)=>arr.filter(fn).length
const producto=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const norma=a=>Math.sqrt(producto(a,a))
const correlacion=(a,b)=>+(producto(a,b)/(norma(a)*norma(b))).toFixed(4)
const amplitud=a=>[Math.min(...a),Math.max(...a)]
function ventana(ini,fin,poses=medidas){
 const serie=poses.filter(d=>d[1]>=ini&&d[1]<fin)
 const seleccion=serie.filter(d=>Math.abs(d[5])>=380)
 const mano=serie.map(d=>d[4]),bota=serie.map(d=>d[5]),hombro=serie.map(d=>d[6])
 return {primero:ini,finExcluido:fin,simulaciones:serie.length,ramal:conteo(serie,r=>r[3]),
  distanciasGrandes:seleccion.length,adelantaManoDelMismoLado:conteo(seleccion,r=>r[4]*r[5]>0),
  semejanzaManoBota:correlacion(mano,bota),semejanzaHombroBota:correlacion(hombro,bota),
  mano_mm:amplitud(mano),bota_mm:amplitud(bota),hombro_mm:amplitud(hombro),
  alturaCabeza_mm:amplitud(serie.map(d=>d[10])),lateralCabeza_mm:amplitud(serie.map(d=>d[9]))}
}
const intervalos=[[690,778],[1410,1500],[1800,1832],[1600,3100],[2551,2586],[2950,3009]]
const ventanas=intervalos.map(([a,b])=>ventana(a,b))
const dibujos=intervalos.map(([a,b])=>ventana(a,b,cuadros))
const postura=Object.fromEntries(['locomocion','vestuario','espera','pisadas','viraje','motor','distancia']
 .map(n=>'PrototipoWeb/'+n+'.js').filter(n=>existsSync(resolve(proyecto,n))).map(n=>[n,sha(n)]))
const resumen={postura,figuras:sha('PrototipoWeb/figuras.js'),ramal:sha('PrototipoWeb/ramal.js'),
 actuacion:conActuacion?sha('PrototipoWeb/actuacion.js'):null,videoFuente:ref.fuentes_sha256['Jugar.html'],Hz:60,comparadas:metrics.length,diferencia,sinCamara,admitirOtraCamara:!!opcion,desviaciones,ventanas,dibujos}
console.log('Desviaciones de recorrido',desviaciones,'Muestras de avance',dibujos[3],cuadros.filter(d=>[2564,2575].includes(d[1])))
assert.equal(metrics.length,ref.muestras.length)
assert.ok(sinCamara<1e-5,'No coincide la trayectoria de la grabación. Diferencia máxima '+sinCamara)
if(!opcion)assert.ok(diferencia<1e-5,'No coincide la cámara. Diferencia máxima '+diferencia)
writeFileSync(destino,JSON.stringify({...resumen,campos:['paso','cuadro','m_s','ramal','palmas_mm','botas_mm','hombros_mm','pelvisX_mm','pelvisY_mm','cabezaX_mm','cabezaY_mm','vueloI_mm','vueloD_mm','palmaIZ_mm','palmaDZ_mm'],medidas,cuadros}))
