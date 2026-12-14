import {registerHooks}from'node:module'
import {readFileSync,writeFileSync}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const read=p=>readFileSync(new URL(p,import.meta.url)),json=p=>JSON.parse(read(p)),sha=p=>createHash('sha256').update(read(p)).digest('hex')
const web='../../../../PrototipoWeb/',d='../../../../Arte/Precision/Paso591/'
const documentos=[d+'mobiliario_jardin.json',d+'Merlones/mobiliario_merlones.json']
const aportes=documentos.flatMap(json)
const activos=new Set(aportes.map(r=>r.id))
const contornos=json(web+'contornos.json')
const controles=['camino.mjs',...documentos,...['motor.js','geo.js','mision.js','control.json','contornos.json','transeuntes.js','borde.js'].map(n=>web+n)]
const archivos=Object.fromEntries(controles.map(p=>[p,sha(p)]))
const root=new URL(web+'contornos.json',import.meta.url).href
async function motor(con){
 const sufijo=con?'?con':'?sin'
 const objetos=contornos.filter(row=>!activos.has(row.id))
 if(con)objetos.push(...aportes)
 let n=0
 const h=registerHooks({resolve(nombre,c,seguir){
  const m=seguir(nombre,c)
  if(!c.parentURL?.endsWith(sufijo))return m
  if(m.url===root){
   n++
   return {...m,url:'data:application/json,'+encodeURIComponent(JSON.stringify(objetos)),format:'json'}
  }
  return m.url.endsWith('.js')?{...m,url:m.url+sufijo}:m
 }})
 try{
  const [geo,world,escena]=await Promise.all(['geo.js','motor.js','mision.js'].map(p=>import(web+p+sufijo)))
  assert.equal(n,1)
  return{...geo,...world,...escena}
 }finally{h.deregister()}
}
const dt=1/60,red=n=>+n.toFixed(5)
const log={fecha:'2026-12-14',hz:60,archivos,casos:[]}
function simulacion(m,paso,turno,traza){
 let w=new m.World()
 const ruta={paso,turno,tramos:[],acciones:[],controles:[],recargas:[],pasos:0,distancia:0,carga:0,solapes:{},tension:0}
 let huella=createHash('sha256'),debug=process.argv.includes('--ver')
 w.data.lab=true;assert(w.configure(false,true));w.updateNPCs()
 const marca=evento=>{
  const {p,m:q,s}=w.data
  const o={evento,pos:p.map(red),mula:q.map(red),carga:w.state.carga,pan:w.state.pan,cola:w.state.cola,horario:w.state.horario,abierto:w.state.abierto,reloj:[s.dia,red(s.minuto)],sacos:{...s.sacos},ramal:s.ramal,adelanto:s.adelanto,deuda:{...s.deuda},revision:s.revision,diaDevuelto:s.diaDevolucionTardia}
  ruta.controles.push(o)
  if(debug)console.log(evento,o.pos,o.mula,o.carga,o.reloj,o.pan,o.cola)
 }
 const act=(id,k)=>{
  const s=w.data.s,rev=s.revision,ctx=w.context(id),opciones=m.ficha(s,id,ctx).opciones
  assert(opciones.some(o=>o.id===k),JSON.stringify({id,k,opciones,ctx,position:w.data.p,animal:w.data.m}))
  const r=w.act(id,k)
  assert(r.ok,JSON.stringify({id,k,msg:r.texto,cerca:w.nearby()}))
  assert(m.validar(w.data.s))
  assert.equal(w.data.s.revision,rev+1)
  ruta.acciones.push({id,k,rev:rev+1,distanciaMula:red(ctx.distanciaMula),caminoMula:ctx.pasoMula})
  marca(id+'.'+k)
 }
 const recarga=nombre=>{
   const copia=JSON.parse(JSON.stringify(w.data))
   w=new m.World(m.restore(copia))
   assert(w.configure(false,true));w.updateNPCs()
   assert.deepEqual(w.data.s,copia.s)
   for(const k of['p','m'])assert.deepEqual(w.data[k],copia[k])
   ruta.recargas.push({nombre,pasos:ruta.pasos,estado:structuredClone(w.data.s.sacos),revision:w.data.s.revision})
 }
 const giro=ruta.giro=[]
 let trasCuenta=false
 const tick=()=>{
  const ant=w.data.p;w.step(dt,{})
  const {p,m:q,s}=w.data,v=w.camera(dt,false,false),ds=m.dist(p,ant)
  ruta.pasos++
  if(trasCuenta&&giro.length<280){
   const [x,y]=v.position,altura=v.z
   const cerca=m.wall(v.position,.9,true,v.z)
   const ant=giro.at(-1)
   const mov=ant?Math.hypot(x-ant[7],y-ant[8],altura-ant[9]):0
   const varGiro=ant?Math.abs(m.angle(v.yaw-ant[10]))*180/Math.PI:0
   giro.push([ruta.pasos,...p,m.height(p),...q,m.height(q),x,y,altura,v.yaw,v.pitch,v.arm,+v.shoulder,mov,varGiro,cerca?.d??9,m.dist(p,q),w.follow?.rodeo??0])
  }
  assert(ds<.08)
  ruta.distancia+=ds
  if(w.state.carga)ruta.carga+=ds
  if(s.ramal){
   assert(!m.onStairs(q))
   ruta.tension=Math.max(ruta.tension,m.dist(p,q))
  }
  for(const [k,pt,r,z]of [['persona',p,.2745],['mula',q,.5695],['camara',v.position,.0495,v.z]]){
   const muro=m.wall(pt,r,true,z)
   if(muro){const nombre=k+'_'+muro.id;ruta.solapes[nombre]=(ruta.solapes[nombre]||0)+1}
  }
  huella.update(JSON.stringify([p,q,m.height(p),m.height(q),v,s.revision,s.dia,s.minuto]))
  traza.push([p[0],p[1],m.height(p),q[0],q[1],m.height(q),v.position[0],v.position[1],v.z,s.revision,s.dia,s.minuto])
 }
 const ir=(fin)=>{
   const l=Array.isArray(fin)?m.path([w.data.p,fin]):m.main
   const destino=Array.isArray(fin)?l.length:fin
   const origen=l.near(w.data.p).m
   const dir=Math.sign(destino-origen)
   const inicio=ruta.pasos,s0=ruta.distancia
   w.startWalk(l,dir,1.65,destino)
   let stop=0
   while(w.follow&&ruta.pasos-inicio<16000){
    tick()
    if(w.speed<.01)stop++
   }
   const tramo={desde:red(origen),a:fin,pasos:ruta.pasos-inicio,detenido:stop,distancia:red(ruta.distancia-s0),pos:w.data.p.map(red),animal:w.data.m.map(red),error:red(m.dist(w.data.p,l.at(destino))),mensaje:w.info}
   if(debug)console.log(tramo)
   assert(tramo.error<.80&&tramo.mensaje==='Fin del recorrido.',JSON.stringify(tramo))
   ruta.tramos.push(tramo)
 }
 const alba=()=>act('descanso','amanecer')
 const tomar=()=>act('mula','tomar')
 act('descanso','callar')
 ir(53.8);ir([54.5,-18.5]);act('martin','reparar');ir(m.main.at(53.8))
 ir(1.7);tomar();ir(158)
 act('corral','cargarS2');act('corral','cargarS1')
 recarga('corral')
 if(paso){
  ir(183);act('cuenta','seis')
  recarga('cuenta');trasCuenta=true
  ir(160)
 }
 ir(21);ir([27,-38.5])
 act('ines','descargarS2')
 if(turno){
  alba();recarga('alba_con_saco')
  assert.equal(w.state.carga,1)
  assert.equal(w.state.pan,3)
 }
 act('ines','descargarS1')
 assert.equal(w.data.s.diaDevolucionTardia,turno?3:2)
 recarga('tras_entrega')
 assert.equal(w.state.pan,3)
 alba()
 assert.equal(w.state.pan,8)
 assert.equal(w.state.cola,4)
 assert.equal(w.data.s.resolucion,'silencio')
 assert.equal(w.data.s.deuda.elvira,1)
 assert.equal(w.data.s.adelanto,'cancelado')
 assert.equal(w.data.s.auxilio,false)
 recarga('alba_reparada')
 ruta.sha256=huella.digest('hex')
 for(const k of ['distancia','carga','tension'])ruta[k]=red(ruta[k])
 ruta.segundos=red(ruta.pasos/60)
 console.log('RECORRIDO',paso,turno,ruta.pasos,ruta.distancia,ruta.carga,ruta.tension,ruta.solapes)
 return ruta
}
const sin=await motor(false),con=await motor(true)
for(const [paso,turno] of [[true,true],[false,false]]){
 const a=[],b=[];const referencia=simulacion(sin,paso,turno,a)
 const ensayo=simulacion(con,paso,turno,b)
 const coinciden=referencia.sha256===ensayo.sha256
 assert.equal(a.length,b.length)
 const diferencias={pasos:a.length}
 for(const [nombre,k]of [['Elvira',0],['Mula',3],['Cámara',6]]){
  const med=diferencias[nombre]={primer_paso:null,paso_maximo:null,max_d3_m:0,ultimo_d3_m:0}
  for(let i=0;i<a.length;i++){
   const d=Math.hypot(...a[i].slice(k,k+3).map((v,j)=>v-b[i][j+k]))
   if(d>1e-7&&med.primer_paso===null)med.primer_paso=i+1
   if(d>med.max_d3_m){med.max_d3_m=d;med.paso_maximo=i+1;med.lugar_original=a[i].slice(k,k+3).map(red)}
   med.ultimo_d3_m=d
   assert(a[i].slice(9).every((v,j)=>v===b[i][9+j]))
  }
  med.max_d3_m=red(med.max_d3_m);med.ultimo_d3_m=red(med.ultimo_d3_m)
 }
 if(paso){
  for(const r of [referencia,ensayo]){
   const datos=r.giro
   const summary={comienza:datos[0][0],termina:datos.at(-1)[0]}
   for(const [k,j]of [['camara_max_paso_m',14],['camara_max_grados',15],['elvira_mula_min_m',17],['camara_muro_min_m',16]]){
    const pivot=(j<16?Math.max:Math.min)(...datos.map(d=>d[j]))
    summary[k]={valor:red(pivot),paso:datos.find(d=>d[j]===pivot)[0]}
   }
   summary.hombro=datos.filter(d=>d[13]).length
   summary.lado=[...new Set(datos.map(d=>d[18]))]
   r.giro=summary
   console.log(summary)
   if(process.argv.includes('--guardar')){
    const cabecera='paso;X;Y;Z;mulaX;mulaY;mulaZ;camX;camY;camZ;rumbo_rad;inclinacion_rad;brazo;hombro;paso_camara_m;giro_camara_grados;muro_m;distancia_mula_m;lado'
    const filas=datos.map(d=>d.map(red).join(';'))
    writeFileSync(new URL(r===referencia?'GiroReferencia.csv':'GiroEnsayo.csv',import.meta.url),'\ufeff'+[cabecera,...filas].join('\n')+'\n')
   }
  }
 }
 const ultima=r=>r.controles.at(-1)
 for(const k of ['sacos','reloj','pan','cola','deuda','diaDevuelto'])assert.deepEqual(ultima(ensayo)[k],ultima(referencia)[k])
 assert.equal(Object.keys(ensayo.solapes).length,0)
 console.log(diferencias)
 log.casos.push({referencia,ensayo,coinciden,diferencias})
 console.log('Coincidencia SHA',coinciden)
}
for(const p of controles)assert.equal(archivos[p],sha(p))
if(process.argv.includes('--guardar'))writeFileSync(new URL('Resultado.json',import.meta.url),JSON.stringify(log,null,1)+'\n')
