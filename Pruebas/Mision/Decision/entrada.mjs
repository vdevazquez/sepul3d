// Banco de cámara de la primera partida. La prueba web repite las pulsaciones
// y verifica que estas posiciones del motor coinciden con la interacción real.
import {existsSync,readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const [proyecto,ruta,...elegir]=process.argv.slice(2)
if(!ruta)throw Error('Indica la raíz del proyecto y la carpeta de resultados.')
const url=k=>pathToFileURL(resolve(proyecto,'PrototipoWeb',k))
const {World,comienzo,C,angle,bearing}=await import(url('motor.js'))
const {dist,height,clamp,wall,usarNube}=await import(url('geo.js'))
const abrirGuion=nombre=>Function('return ('+readFileSync(new URL(nombre,import.meta.url))+'\n)')()()
const lista=abrirGuion('entrada.js')
const sinConsulta=elegir.indexOf('--sin-consulta')>=0
if(sinConsulta)elegir.splice(elegir.indexOf('--sin-consulta'),1)
const medir=elegir.includes('--coste')
if(medir){
 elegir.splice(elegir.indexOf('--coste'),1)
 if(typeof process.threadCpuUsage!=='function')throw Error('Esta medición requiere process.threadCpuUsage, disponible en Node 24.')
}
const indice=elegir.indexOf('--agrupar-raton')
const grupo=indice<0?1:Number(elegir.splice(indice,2)[1])
if(!Number.isInteger(grupo)||grupo<1||grupo>15)throw Error('Indica un grupo de uno a quince pasos.')
const fechar=elegir.includes('--fechar-raton')
if(fechar)elegir.splice(elegir.indexOf('--fechar-raton'),1)
const teclado=fechar?(await import(url('teclas.js'))).teclado:null
if(fechar&&!teclado?.()?.mirar)throw Error('Este ensayo requiere una versión que registre los tiempos del puntero.')
const sha=f=>createHash('sha256').update(readFileSync(f)).digest('hex')
const fuentes=Object.fromEntries(['motor.js','geo.js','control.json','viraje.js','distancia.js'].filter(k=>existsSync(url(k))).map(k=>[k,sha(url(k))]))
fuentes.entrada=sha(new URL('entrada.js',import.meta.url))
const grados=r=>180*r/Math.PI
const red=x=>+Number(x).toFixed(5)
const pos=a=>a.map(red)
const dt=1/60
const F=Math.tan(C.fovVertical*Math.PI/360)
mkdirSync(ruta,{recursive:true})
function reloj(){
 const t=process.threadCpuUsage()
 return [t.user+t.system,performance.now()*1000]
}
function simular(guion,suave,primera,tiempos){
 const d=comienzo()
 const conMula=guion.some(([,teclas=''])=>teclas.includes('r'))
 const raton=teclado?.()
 d.lab=usarNube
 const w=new World(d)
 w.configure(false,true)
 const serie=[]
 let previo,metros=0
 function registrar(v,i){
  const pp=[...v.position,v.z]
  const anterior=previo??{pp,mirada:v.yaw,pitch:v.pitch,angulo:d.a,p:d.p,brazo:v.arm}
  const dx=d.p[0]-v.position[0],dy=d.p[1]-v.position[1],dz=height(d.p)-v.z
  const adelante=dx*Math.sin(v.yaw)+dy*Math.cos(v.yaw),lado=dx*Math.cos(v.yaw)-dy*Math.sin(v.yaw)
  const punto=h=>{
   const fondo=adelante*Math.cos(v.pitch)-(dz+h)*Math.sin(v.pitch)
   const arriba=adelante*Math.sin(v.pitch)+(dz+h)*Math.cos(v.pitch)
   return fondo>.052?pos([.5+lado/(2*F*fondo*16/9),.5-arriba/(2*F*fondo)]):null
  }
  const salto=Math.hypot(...pp.map((x,j)=>x-anterior.pp[j]))
  const q=wall(v.position,.18,d.lab,v.z)
  const giro=grados(angle(v.yaw-anterior.mirada))
  const paso=dist(d.p,anterior.p)
  metros+=paso
  serie.push({i,t:red(i/60),p:pos(d.p),m:pos(d.m),a:red(d.a),yaw:red(d.yaw),pitch:red(d.pitch),zoom:red(d.zoom),
    v:red(w.speed),avance:red(paso),metros:red(metros),girando:red(grados(angle(d.a-anterior.angulo))),
    cam:pos(pp),alto:red(v.z-height(v.position)),mirada:red(v.yaw),inclinacion:red(v.pitch),brazo:red(v.arm),hombro:v.shoulder,presencia:red(v.presencia??(v.shoulder?0:1)),choque:q?.id??null,
    giro:red(giro),vertical:red(grados(v.pitch-anterior.pitch)),salto:red(salto),
    testa:v.shoulder?null:punto(1.63),suelo:v.shoulder?null:punto(0),lado:red(w.side),fraccion:red(w.arm),
    acerca:w.nearby(),fila:w.enLaFila().map(k=>k.nombre),
    ...(conMula?{ma:red(d.ma),ms:red(w.ms),ramal:!!d.s.ramal}:{} )})
  previo={pp,mirada:v.yaw,pitch:v.pitch,angulo:d.a,p:d.p,brazo:v.arm}
 }
 registrar(w.camera(dt,primera,suave),0)
 let n=0
 let rAnterior=false
 for(const [ticks,teclas='',mx=0,my=0,rueda=0] of guion){
   if(teclas.includes('r')&&!rAnterior){
     const resultado=w.act('mula',d.s.ramal?'soltar':'tomar')
     if(!resultado.ok)throw Error('No se pudo manejar el ramal en el paso '+n+'. '+resultado.texto)
   }
   rAnterior=teclas.includes('r')
  const u={x:+teclas.includes('d')-teclas.includes('a'),y:+teclas.includes('w')-teclas.includes('s'),
   run:teclas.includes('+'),look:!!(mx||my),turn:0}
  if(raton){
    if(rueda)raton.puntero(n*dt*1000+1,'rueda',0,rueda)
    if(mx||my)raton.puntero(n*dt*1000+2,'inicio')
  }else if(rueda)d.zoom=clamp(d.zoom+rueda*.004,1.15,5.9)
  for(let j=1;j<=ticks;j++){
   // Modelo de entrada por lotes. Se entrega antes del primer paso todo
   // el movimiento del grupo. Cada instrucción empieza un grupo nuevo.
   const mov=a=>(j-1)%grupo===0?Math.round(a*Math.min(ticks,j+grupo-1)/ticks)-Math.round(a*(j-1)/ticks):0
   if(raton){
     // Entregar el mismo lote de eventos antes del primer paso, esta vez
     // con su hora individual para que el juego los consuma cuando toque.
     if((mx||my)&&(j-1)%grupo===0)for(let k=j;k<=Math.min(ticks,j+grupo-1);k++){
        const pixel=a=>Math.round(a*k/ticks)-Math.round(a*(k-1)/ticks)
        raton.puntero((n+1+k-j)*dt*1000-1,'giro',pixel(mx),pixel(my))
     }
     u.look=raton.mirar((n+1)*dt*1000,d)
   }else{
     d.yaw+=mov(mx)*.004
     d.pitch=clamp(d.pitch+mov(my)*.003,-.42,1.05)
   }
   const t0=tiempos?reloj():0
   w.step(dt,u)
   const t1=tiempos?reloj():0
   const vista=w.camera(dt,primera,suave)
   const t2=tiempos?reloj():0
   const dibujo=sinConsulta?vista:w.camera(0,primera,suave)
   if(tiempos){
     const t3=reloj()
     tiempos.push([t1[0]-t0[0],t2[0]-t1[0],t3[0]-t2[0],t3[0]-t0[0],
       t1[1]-t0[1],t2[1]-t1[1],t3[1]-t2[1],t3[1]-t0[1]])
   }
   registrar(dibujo,++n)
  }
  if(raton&&(mx||my))raton.puntero(n*dt*1000+.5,'fin')
 }
 return serie
}
function resumen(serie){
 const max=k=>serie.reduce((a,b)=>Math.abs(a[k])>=Math.abs(b[k])?a:b)
 const picos=Object.fromEntries(['salto','giro','vertical','v','girando'].map(k=>[k,[max(k).i,max(k)[k]]]))
 const transiciones=serie.slice(1).map((q,i)=>[q.i,red(Math.abs(q.presencia-serie[i].presencia))])
 const mayor=transiciones.reduce((x,y)=>x[1]>=y[1]?x:y)
 const ultimo=serie.at(-1),cambia=serie.filter((q,i)=>i&&q.hombro!==serie[i-1].hombro)
 return {t:ultimo.t,m:ultimo.metros,p:ultimo.p,medidas:serie.length,picos,
   sinAvance:serie.filter(o=>o.v<.03).length,oculto:serie.filter(o=>o.hombro).length,alturaMin:Math.min(...serie.map(o=>o.alto)),mezcla:serie.filter(o=>o.presencia>0&&o.presencia<1).length,saltoPresencia:mayor,
   cortes:cambia.map(q=>[q.i,q.hombro,q.salto,q.vertical]),cerca:serie.filter(o=>o.choque).length,
   fuera:serie.filter(o=>o.testa&&o.testa[1]<0).length,
   recortePies:serie.filter(o=>o.suelo&&o.suelo[1]>1).length,
   indicios:['grano','mula','ines'].map(k=>[k,serie.find(o=>o.acerca.includes(k))?.i])}
}
const resultados={}
function estadistica(filas){
 const s=[...filas].sort((a,b)=>a-b)
 const centil=p=>+s[Math.ceil(s.length*p/100)-1].toFixed(3)
 return {n:s.length,media:+(s.reduce((x,y)=>x+y,0)/s.length).toFixed(2),p50:centil(50),p95:centil(95),p99:centil(99),max:centil(100)}
}
const tiempos=[]
const seleccion=[]
const perfiles=elegir.length?elegir:Object.keys(lista)
for(const [grupo,prueba] of [['giros',/^(hombro|quina|giro)[ID]\d/],['vueltas',/^[MC]/],['roces',/^roce[ID]/],['ramales',/^ramal[ID]/]]){
 if(!perfiles.some(k=>k===grupo||prueba.test(k)))continue
 const extras=abrirGuion(grupo+'.js')
 Object.assign(lista,extras)
 fuentes[grupo]=sha(new URL(grupo+'.js',import.meta.url))
 if(perfiles.includes(grupo))perfiles.splice(perfiles.indexOf(grupo),1,...Object.keys(extras))
}
if(sinConsulta)fuentes.sinConsulta=true
if(grupo>1)fuentes.pasosPorArrastre=grupo
if(fechar)fuentes.teclas=sha(url('teclas.js'))
if(perfiles.includes('frenada')){
 const i=perfiles.indexOf('frenada')
 perfiles.splice(i,1,...Array.from({length:15},(_,j)=>'soltar'+(147+j)))
}
if(perfiles.includes('inclinaciones')){
 const i=perfiles.indexOf('inclinaciones')
 perfiles.splice(i,1,...[60,120,180,360,540,720,1080].map(t=>'inclinar'+t))
}
for(const codigo of perfiles){
 const [nombre,modo='normal']=codigo.split('_')
 const detencion=nombre.match(/^soltar([1-9]\d{0,3})$/)
 const vertical=Number(nombre.match(/^inclinar([1-9]\d{0,3})$/)?.[1])||0
 const guion=detencion?[[+detencion[1],'s+'],[480]]:vertical?
  [[154,'s+'],[120],[vertical,'',0,180],[120],[vertical,'',0,-180],[120]]:lista[nombre]
 if(!guion)throw Error('Recorrido desconocido: '+nombre)
 const serie=simular(guion,modo==='suave',modo==='ojo')
 if(medir)seleccion.push({codigo,guion,modo,serie})
 const s=resumen(serie)
 if(detencion){
  const tramo=serie.slice(guion[0][0]+1)
  const reposo=tramo.filter(q=>q.v===0)
  s.frenada={pulsado:guion[0][0],reposo:reposo.length,
    reposoConTrama:reposo.filter(q=>q.presencia>0&&q.presencia<1).length,
    presenciaFinal:tramo.at(-1).presencia,brazoFinal:tramo.at(-1).brazo}
 }
 resultados[codigo]=s
 writeFileSync(resolve(ruta,codigo+'.json'),JSON.stringify({fuentes,guion,modo,s,serie}))
 console.log(codigo,s.t,s.m,s.p,s.picos.salto,s.picos.vertical,s.cortes.slice(0,3),'h',s.oculto,'x',s.cerca)
}
writeFileSync(resolve(ruta,'Indice.json'),JSON.stringify({fuentes,resultados},null,1))
if(medir){
 // En algunos entornos el contador del hilo se actualiza por bloques
 // enteros. Solo se usa para la media del conjunto y se cuentan los ceros.
 const verificar=Array.from({length:3000},()=>{const a=reloj(),b=reloj();return [b[0]-a[0],b[1]-a[1]]})
 const cpu=valores=>({media:estadistica(valores).media,sinIncremento:valores.filter(t=>!t).length})
 const verificacion={cpu:cpu(verificar.map(t=>t[0])),transcurrido:estadistica(verificar.map(t=>t[1]))}
 const repeticiones=[]
 const costes=t=>Object.fromEntries(['simulacion','camara','consulta','total'].map((k,i)=>
   [k,{cpu:cpu(t.map(f=>f[i])),transcurrido:estadistica(t.map(f=>f[i+4]))}]))
 // La primera ejecución de cada viaje se usa para calentar y comprobar
 // posiciones. Se repite el conjunto completo tres veces en el mismo orden.
 for(let ronda=0;ronda<3;ronda++){
   const muestra=[]
   for(const {codigo,guion,modo,serie} of seleccion){
      const replica=simular(guion,modo==='suave',modo==='ojo',muestra)
      if(JSON.stringify(replica)!==JSON.stringify(serie))throw Error('El recorrido cambió al medir '+codigo)
   }
   repeticiones.push(costes(muestra))
   for(const f of muestra)tiempos.push(f)
 }
 const informe={fuentes,node:process.version,plataforma:process.platform,arquitectura:process.arch,
   unidad:'microsegundos',cpu:'hilo principal',transcurrido:'reloj monotónico',perfiles,verificacion,repeticiones,conjunto:costes(tiempos)}
 writeFileSync(resolve(ruta,'Coste.json'),JSON.stringify(informe,null,1))
}
