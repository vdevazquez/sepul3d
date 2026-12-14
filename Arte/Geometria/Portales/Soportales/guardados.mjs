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
const problemas=[]
const contar=(d,t)=>d[t]=(d[t]??0)+1
const casos=[],primero={}
const bloquea=(g,p,r,m)=>!!(g.wall(p,r,true)||g.invadido(p,r)||(m&&g.onStairs(p)))
const rad=[C.radioElvira-.0005,C.radioMula-.0005]
const riesgo=(g,d)=>Number(bloquea(g,d.p,rad[0],false))+2*Number(bloquea(g,d.m,rad[1],true))
const analizar=(p,m,modo,juntos,semilla)=>{
 const d=spawn()
 d.lab=true;d.p=p;d.m=m;d.s.ramal=juntos
 if(juntos){d.trail=[p,m];d.ma=Math.atan2(p[0]-m[0],p[1]-m[1])}
 if(riesgo(viejo,d))return
 d.plano=6
 const problema=riesgo(act,d)
 if(!problema)return
 const revisar=(plano,lab=true)=>{
  const aux=structuredClone({...d,plano,lab})
  try{
   const cambio=adaptarPlano(restore(aux))
   const error=riesgo(act,aux)
   const cruce=!act.clear(d.p,aux.p,.045,false)||!act.clear(d.m,aux.m,.045,false)
   const distM=act.dist(aux.p,aux.m),par=distM<C.radioElvira+C.radioMula-.0005
   const ramal=juntos&&(distM>3.1||!act.clear(aux.p,aux.m,.1,true))
   const estado=JSON.stringify(d.s)===JSON.stringify(aux.s)
   return {cambio,error,cruce,par,ramal,estado,delta:Math.max(act.dist(d.p,aux.p),act.dist(d.m,aux.m)),origen:[p,m],fin:[aux.p,aux.m]}
  }catch(e){return {mens:e.message}}
 }
 const r6=revisar(6),r5=revisar(5),base=revisar(6,false)
 if(r6.error){
  const error=[]
  for(const [k,r] of rad.entries()){
   const c=r6.fin[k]
   error.push([act.wall(c,r,true),act.invadido(c,r),act.height(c),act.onStairs(c)])
  }
  problemas.push({modo,semilla,problema,error,r6})
 }
 const q={modo,semilla,problema,r6,r5,base}
 casos.push(q)
 if(primero[modo]===undefined)primero[modo]=q
}
for(const [idx,r]of rad.entries()){
 for(let j=0;j<(full?77:27);j++){
  const s=marco.ancho_m*(j+.5)/(full?77:27)
  for(const e of (full?[.012,.05,.09,.13,.17,.22,.26,.31]:[.016,.115,.225])){
   const d=r+e,p=z(d,s),a=spawn()
   analizar(idx?a.p:p,idx?p:a.m,idx?'mula':'Elvira',false,[s,d])
   if(!idx&&Math.abs(e-.115)<.03){
    const libre=z(1.17,s>4?s-1.29:s+1.29)
    analizar(p,libre,'ramal',true,[s,d])
   }
  }
 }
}
const sucinto=l=>{
 const d={analizados:l.length}
 for(const version of ['r6','r5','base']){
  const v={maximo_m:0}
  for(const q of l){
   const r=q[version]
   if(r.mens){contar(v,'excepciones');continue}
   for(const k of ['cambio','error','cruce','par','ramal'])if(r[k])contar(v,k)
   if(!r.estado)contar(v,'error_mision')
   v.maximo_m=Math.max(v.maximo_m,r.delta)
  }
  v.maximo_m=+v.maximo_m.toFixed(5)
  d[version]=v
 }
 return d
}
const total=sucinto(casos)
const recuento=Object.fromEntries(['Elvira','mula','ramal'].map(m=>[m,sucinto(casos.filter(q=>q.modo===m))]))
const excepciones=casos.filter(q=>['r6','r5'].some(k=>q[k].mens||q[k].par||q[k].cruce||q[k].ramal)).slice(0,4)
const informe={plano:PLANO,anadido_al_catalogo:estado,muestra:full?'amplia':'breve',protocolo:'Se eligen guardados que no invaden la versión sin las cajas y sí invaden la banda propuesta. Comparación al cargar con plano 6, plano 5 y modo de referencia. El campo error en el modo de referencia informa de solape hipotético si se activara el laboratorio, sin que aplique a dicha partida.',sha256:Object.fromEntries(['geo.js','continuidad.js','recuperarSoportal.js','contornos.json','motor.js','viraje.js','distancia.js','contactoMula.js','control.json','borde.js','../Arte/Referencias/Sur18/techo.js'].map(n=>[n,sha(bytes(web+n))])),total,recuento,primero,excepciones,problemas:problemas.slice(0,8)}
console.log(PLANO,estado,total,recuento)
writeFileSync(url('Guardados_'+PLANO+'.json'),JSON.stringify(informe,null,2)+'\n')
