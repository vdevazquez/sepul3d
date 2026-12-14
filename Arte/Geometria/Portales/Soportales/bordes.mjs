/** Comprueba la recuperación en memoria de posiciones anteriores a los cierres del 19.
 * Ejecutar con Node 24. No se lee ni se escribe ninguna partida real. */
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const url=p=>new URL(p,import.meta.url)
const bytes=p=>readFileSync(url(p))
const sha=b=>createHash('sha256').update(b).digest('hex')
const web='../../../../PrototipoWeb/'
const marco=JSON.parse(bytes('Medida19.json'))
const fondo=JSON.parse(bytes('Cierre19.json')).map(c=>({...c,id:'Sur19'}))
const activos=JSON.parse(bytes(web+'contornos.json'))
const descartar=o=>o.id==='Sur19'&&o.elemento?.startsWith('España 19 · ')
const copia=activos.filter(o=>!descartar(o))
const incorporados=activos.filter(descartar)
const estado=incorporados.length>0
if(estado&&JSON.stringify(incorporados)!==JSON.stringify(fondo))throw Error('Los cierres actuales difieren del estudio')
const geo=url(web+'geo.js').href,co=url(web+'contornos.json').href
registerHooks({
 resolve(spec,ctx,next){
  if(ctx.parentURL===geo+'?previo'&&spec==='./contornos.json')return {url:co+'?previo',shortCircuit:true}
  return next(spec,ctx)
 },
 load(u,ctx,next){
  if(u===co||u===co+'?previo')return {format:'json',source:JSON.stringify(u===co?[...copia,...fondo]:copia),shortCircuit:true}
  return next(u,ctx)
 }
})
const viejo=await import(geo+'?previo')
const act=await import(geo)
const {PLANO,adaptarPlano}=await import(url(web+'continuidad.js').href)
const {spawn,restore,C,World}=await import(url(web+'motor.js').href)
const full=process.argv.includes('--amplia')
const z=(d,u)=>marco.origen.map((a,i)=>a+u*marco.direccion[i]+d*marco.exterior[i])
const casos=[],primero={}
const bloquea=(g,p,r,m)=>!!(g.wall(p,r,true)||g.invadido(p,r)||(m&&g.onStairs(p)))
const rad=[C.radioElvira-.0005,C.radioMula-.0005]
const riesgo=(g,d)=>Number(bloquea(g,d.p,rad[0],false))+2*Number(bloquea(g,d.m,rad[1],true))
const {cuello,hueco,radioTestera}=await import(url(web+'contactoMula.js').href)
const bordeHocico=process.argv.includes('--testera')
const sueltos=process.argv.includes('--sueltos')
const carga='../../../../Pruebas/Mision/Partidas/05_Camino_del_Trigo.json'
const ejemplo=JSON.parse(bytes(carga))
const hashAntes=Object.fromEntries(['geo.js','continuidad.js','recuperarSoportal.js','motor.js','viraje.js','distancia.js','contactoMula.js','control.json','borde.js','../Arte/Referencias/Sur18/techo.js','contornos.json'].map(k=>[k,sha(bytes(web+k))]))
const limite=C.radioElvira+C.radioMula
const ciego=(g,v)=>!!(bloquea(g,v[0],v[1]-.0005,false)||bloquea(g,v[3].extremo,v[1]-.0005,false)||!g.clear(v[0],v[3].extremo,v[1]-.0005,true))
const rango=(g,d)=>{
 const c=cuello(d.m,d.ma),h=hueco(d.p,c)
 const q=g.dist(d.p,d.m)
 return {r:q,pared:riesgo(g,d),cabeza:h,animal:ciego(g,c),pareja:q<limite-.0005,contacto:h<-.0005,
  tenso:d.s.ramal&&q>3.15+1e-7,pared_hilo:d.s.ramal&&!g.clear(d.m,d.p,.06,true),sobre_escalera:g.onStairs(d.p)}
}
const campos=['pared','pareja','contacto','tenso','pared_hilo','sobre_escalera','animal']
const def=()=>({cuenta:0,invade:0,pared:0,pareja:0,contacto:0,tenso:0,pared_hilo:0,sobre_escalera:0,animal:0,reabrir:0,mision:0,perdida:0,excepcion:0,dist_min:Infinity,dist_max:0,testera_min:Infinity,deltap:0,deltam:0})
const grupos={'ambos':def(),'Elvira':def(),'mula':def()}
const totales=def()
let referencia='sin prueba'
const probar=(s,h,m,q,j)=>{
 const avance=q*q-(h-m)**2
 if(avance<=0)return
 const ms=s+j*Math.sqrt(avance)
 if(ms<.16||ms>marco.ancho_m-.18)return
 const p=z(h,s),b=z(m,ms)
 if(!act.invadido(p,rad[0])&&!act.invadido(b,rad[1]))return
 const d=structuredClone(ejemplo)
 d.plano=6;d.s.ramal=!sueltos;d.p=p;d.m=b;d.trail=[p.slice(),b.slice()];d.impulso=[.03,-.01]
 d.ma=Math.atan2(b[0]-p[0],b[1]-p[1])
 const orientacion=Math.atan2(j*marco.direccion[0],j*marco.direccion[1])
 // Se prueban animales de costado y con el cuello tangente a la dirección del ramal.
 let orientaciones=[orientacion,orientacion+Math.PI,orientacion-.9*j,orientacion+1.2*j]
 if(bordeHocico){
   // Límite de la cápsula de contacto de la cabeza a 1 mm, con la elevación de la calle.
   const phi=Math.atan2(p[0]-b[0],p[1]-b[1])
   orientaciones=[]
   for(const signo of [1,-1]){
     let iz=0,dr=Math.PI*.5
     if(hueco(p,cuello(b,phi))>.001)continue
     for(let k=0;k<22;k++){
       const u=(iz+dr)*.5
       if(hueco(p,cuello(b,phi+u*signo))<.001)iz=u
       else dr=u
     }
     orientaciones.push(phi+dr*signo)
   }
 }
 let geom,desde=false
 for(const ma of orientaciones){
  d.ma=ma
  geom=rango(viejo,d)
  if(!campos.some(k=>geom[k])){desde=true;break}
 }
 if(!desde)return
 const actual=rango(act,d)
 const motivo=actual.pared===3?'ambos':actual.pared===1?'Elvira':'mula'
 let nuevo,despues,error,reabierto=true,mision=true,rescate=false,fold
 try{
  const obj=new World(restore(JSON.parse(JSON.stringify(d))))
  nuevo=obj.data
  rescate=obj.ajustePlano
  despues=rango(act,nuevo)
  const copia=new World(restore(JSON.parse(JSON.stringify(nuevo))))
  reabierto=!copia.ajustePlano&&JSON.stringify(nuevo)===JSON.stringify(copia.data)
  mision=JSON.stringify(d.s)===JSON.stringify(nuevo.s)&&JSON.stringify(nuevo.s)===JSON.stringify(copia.data.s)
  fold=JSON.stringify(copia.data.s.sacos)
 }catch(e){error=e.message}
 const cambiar=motivo=>{if(!primero[motivo])primero[motivo]={s,h,m,q,j,ms,ma:d.ma,causa:motivo,original:{p:d.p,m:d.m},antes:geom,ahora:actual,fin:nuevo?{p:nuevo.p,m:nuevo.m}:null,despues,error}}
 for(const g of [totales,grupos[motivo]]){
  g.cuenta++
  if(error){g.excepcion++;cambiar('excepcion');continue}
  if(!rescate){g.perdida++;cambiar('perdida')}
  if(!reabierto){g.reabrir++;cambiar('reapertura')}
  if(!mision){g.mision++;cambiar('mision')}
  if(campos.some(k=>despues[k]))g.invade++
  for(const k of campos)if(despues[k]){g[k]++;cambiar(k)}
  g.dist_min=Math.min(despues.r,g.dist_min)
  g.dist_max=Math.max(despues.r,g.dist_max)
  g.testera_min=Math.min(despues.cabeza,g.testera_min)
  g.deltap=Math.max(g.deltap,act.dist(d.p,nuevo.p))
  g.deltam=Math.max(g.deltam,act.dist(d.m,nuevo.m))
 }
 casos.push({s,h,m,q,j,motivo,despues})
 referencia=fold
}
const rangos=bordeHocico?[.8452,.86,.91,1.02,1.16,1.25,1.40,1.65]:full?[.8452,.846,.858,.883,.94,1.10,1.60,2.95,3.08,3.097,3.125,3.149]:[.846,.875,1.05,3.10,3.149]
const offsets=full?[[.29,.582],[.306,.735],[.31,.933],[.425,1.044],[.46,.645],[.59,.61],[.61,.824],[.99,.59],[1.10,.813],[1.14,.854],[.29,.90],[.533,.942]]:[[.29,.582],[.31,.933],[.425,1.044],[.59,.61],[.99,.59],[.533,.942]]
for(let x=.30;x<7.5;x+=full?.3:.78)
 for(const [h,m]of offsets)for(const q of rangos)for(const j of [1,-1])probar(x,h,m,q,j)
const lista=(fn)=>Object.fromEntries(rangos.map(q=>[q,casos.filter(x=>x.q===q&&fn(x)).length]))
const informe={bordeHocico,sueltos,plano:PLANO,sha256:hashAntes,partida:sha(bytes(carga)),prueba:full?'amplia':'breve',criterio:'Se parte del estado de la partida de demostración 05, con S1 en el horno y S2 en la albarda. Se colocan los dos centros en el corredor de 19. En la serie Sueltos el ramal se deja libre. Antes de migrar se exige una ubicación válida de ambos cuerpos, cuello y, solo con ramal, cuerda respecto a las colisiones anteriores. Después se crea un mundo, se serializa, se abre de nuevo y se comprueba la identidad del estado. No se modifica el juego.',referencia,totales,grupos,distancias_iniciales:lista(()=>true),incidencias_por_distancia:lista(o=>o.despues&&campos.some(k=>o.despues[k])),ejemplos:primero}
console.log(hashAntes['continuidad.js'],totales)
writeFileSync(url((bordeHocico?'Testera_':sueltos?'Sueltos_':'Extremos_')+PLANO+'.json'),JSON.stringify(informe,null,2)+'\n')
