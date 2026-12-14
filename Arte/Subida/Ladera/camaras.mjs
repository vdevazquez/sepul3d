// Node 24. Repetir exactamente las mismas entradas y ambas cámaras en metros locales.
import{readFileSync as read,writeFileSync as write}from'node:fs'
import{resolve,dirname,join}from'node:path'
import{fileURLToPath,pathToFileURL}from'node:url'
import{registerHooks}from'node:module'
import{createHash}from'node:crypto'
import{gzipSync}from'node:zlib'
import assert from'node:assert/strict'
const R=dirname(fileURLToPath(import.meta.url)),S=resolve(R,'..'),W=resolve(S,'../../PrototipoWeb')
import{sinIndice}from'./indice.mjs'
import{orientada}from'./orientar.mjs'
const extra=process.argv.includes('--adicional')
const critico=process.argv.includes('--criticos')
const modo=process.argv[2]||'protegida',rapido=process.argv.includes('--rapido')
const json=p=>JSON.parse(read(p)),sha=p=>createHash('sha256').update(read(p)).digest('hex')
const M=json(join(R,'Alineacion.json')).propuesta,P=json(join(R,'prismas_ladera.json')),ref=json(join(S,'medicion_desembarco.json'))
const f=(dir,n)=>join(dir,n),url=n=>pathToFileURL(f(W,n)).href,motor=url('motor.js'),geo=url('geo.js')
const sumas=Object.fromEntries([[R,'camara.js'],[R,'Techo.json'],[R,'Alineacion.json'],[R,'prismas_ladera.json'],[W,'geo.js'],[W,'motor.js'],[W,'contornos.json'],[W,'control.json']].map(([d,n])=>[n,sha(f(d,n))]))
const id='Margen'
assert(['base','muro','protegida'].includes(modo))
const tiempos={marcha:[],giro:[]}
const previo=modo!=='protegida',quitar=modo==='base'
const hooks=registerHooks({load(path,c,next){
 if(path===url('contornos.json')){
   const normal=json(join(W,'contornos.json'))
   const original=normal.filter(h=>h.id===id)
   if(!quitar&&original.length){
     assert.deepEqual(original,P.map(q=>({...q,id})))
     return next(path,c)
   }
   const origen=normal.filter(h=>h.id!==id)
   const source=JSON.stringify(quitar?origen:[...origen,...P.map(q=>({...q,id}))])
   return {format:'json',source,shortCircuit:true}
 }
 if(path===geo&&process.env.SIN_INDICE)return {format:'module',source:sinIndice(read(join(W,'geo.js'),'utf8')),shortCircuit:true}
 if(path===motor){
   const original=read(join(W,'motor.js'),'utf8')
   const source=previo?original.replace('const ladera=first||','const ladera=true||first||'):orientada(original)
   if(previo&&original.includes('resguardo.proximidad'))assert(source!==original)
   if(source===original)return next(path,c)
   return {format:'module',source,shortCircuit:true}
 }
 return next(path,c)
}})
const {World,spawn,C,bearing}=await import(motor)
const {hill,height,wall,arranqueSubida,dist,move}=await import(geo)
hooks.deregister()
const t=ref.direccion_ascendente,n=ref.normal_positiva,o=ref.extremo
const pos=(s,e=0)=>o.map((q,i)=>q+(s-ref.longitud_eje_m)*t[i]+e*n[i])
const pk=p=>ref.longitud_eje_m+p.reduce((q,y,k)=>q+t[k]*(y-o[k]),0)
const dt=1/C.simulacionHz,red=x=>Math.round(x*1e6)*1e-6
const arista=P.map(({puntos:p,Zsuperior:top,Zinferior:bottom})=>{
 const [x,y]=p[0],a=p[3][0]-x,b=p[3][1]-y,d=a*a+b*b
 return {x,y,a,b,d,top,bottom}
})
function margen(p,z=-Infinity){
 let m=Infinity,cap=0
 const [x,y]=p
 for(let j=0;j<arista.length;j++){
  const e=arista[j],u=x-e.x,v=y-e.y,q=Math.max(0,Math.min(1,(u*e.a+v*e.b)/e.d))
  const d=(u-e.a*q)**2+(v-e.b*q)**2
  if(d<m){m=d;cap=e.top}
 }
 return Math.sqrt(m+Math.max(0,z-cap)**2)
}
const datos=[],pruebas=[]
function crear(p,q,pitch,zoom){
 const d=spawn();d.lab=true;d.entry=-1;d.p=p;d.yaw=d.a=bearing(p,q);d.pitch=pitch;d.zoom=zoom
 const w=new World(d);assert(w.configure(false,true));w.updateNPCs()
 return w
}
function registrar(ens,w){
 const i=pruebas.length,r={i,...ens,pasos:0,actriz:0,lente:0,lente_cerca:0,rasante:0,hombro:0,salto_max:0,min_cuerpo:999,min_lente:999,min_libre:999}
 const digest=createHash('sha256'),f=Buffer.alloc(16)
 let anterior=null
 function medir(){
   const p=w.data.p,t0=performance.now(),c=w.camera(dt,!!ens.primera,!!ens.suave)
   tiempos[ens.caso].push((performance.now()-t0)*1000)
   const z=height(p)
   const mg=margen(p)-C.radioElvira,ml=margen(c.position,c.z),mc=c.z-height(c.position),s=pk(p)
   r.min_cuerpo=Math.min(r.min_cuerpo,mg);r.min_lente=Math.min(r.min_lente,ml);r.min_libre=Math.min(r.min_libre,mc)
   if(mg<-.0005||wall(p,C.radioElvira-.0005,true))r.actriz++
   if(wall(c.position,.12,true,c.z))r.lente++
   if(ml<.12)r.lente_cerca++
   if(mc<.12)r.rasante++
   if(c.shoulder)r.hombro++
   if(anterior){
     const d=Math.hypot(dist(c.position,anterior.position),c.z-anterior.z)
     if(d>r.salto_max){r.salto_max=d;r.pico=[s,...p,c.yaw,c.pitch,c.z,anterior.z,+c.shoulder,+anterior.shoulder].map(red)}
   }
   if(s>=66.6&&s<91.5)datos.push([i,r.pasos,...p,z,...c.position,c.z,c.yaw,c.pitch,+c.shoulder].map(red))
   anterior=c;r.pasos++
   f.writeDoubleLE(p[0],0);f.writeDoubleLE(p[1],8);digest.update(f)
 }
 function fin(ok){
   for(const k of ['min_cuerpo','min_lente','min_libre','salto_max'])r[k]=red(r[k])
   r.fin=ok;r.p=w.data.p.map(red);r.sha_p=digest.digest('hex')
   pruebas.push(r)
 }
 return{medir,fin}
}
function guia(dir,pitch,zoom,suave=false,primera=false){
 const ini=dir===1?67.75:89.24,fin=dir===1?89.24:67.75
 const w=crear(hill.at(ini),hill.at(fin),pitch,zoom),r=registrar({caso:'marcha',dir,ini,fin,pitch,zoom,suave,primera},w)
 w.startWalk(hill,dir,1.65,fin)
 for(let j=0;j<1900&&w.follow;j++){w.step(dt,{});r.medir()}
 r.fin(!w.follow&&Math.abs(hill.near(w.data.p).m-fin)<.18&&w.info.startsWith("Fin"))
}
function girar(s,e,pitch,zoom,signo=1){
 if(critico&&(pitch!==-.42||zoom<1.17))return
 const p=pos(s,e),w=crear(p,pos(s+1,e),pitch,zoom)
 if(wall(p,C.radioElvira,true))return
 const r=registrar({caso:'giro',s,e,pitch,zoom,signo},w)
 const N=rapido?90:210
 for(let j=0;j<N+15;j++){
   w.step(dt,j>14?{turn:signo*2*Math.PI/N/dt}:{})
   r.medir()
 }
 r.fin(true)
}
function cruces(){
 const d={intentos:0,paso:0,roces:0,rodeo:0}
 for(const [pk,x,y,nx,ny] of M.secciones.slice(1,-1))for(const h of [1,-1]){
   const pt=m=>[x+m*nx*h,y+m*ny*h]
   const p=pt(.86)
   if(wall(p,C.radioElvira,true))continue
   const a=move(p,pt(-.86),C.radioElvira,true)
   const j=((a[0]-x)*nx+(a[1]-y)*ny)*h
   if(wall(a,C.radioElvira-.0005,true))d.roces++
   if(j<0)d.paso++
   if(Math.abs((a[0]-x)*ny-(a[1]-y)*nx)>.38)d.rodeo++
   d.intentos++
 }
 return d
}
function infoBloque(caso){
 const pp=pruebas.filter(t=>t.caso===caso)
 const total=k=>pp.reduce((z,x)=>z+x[k],0),min=k=>Math.min(...pp.map(x=>x[k])),max=k=>Math.max(...pp.map(x=>x[k]))
 return{casos:pp.length,pasos:total('pasos'),incompletos:pp.filter(t=>!t.fin).length,cuerpo:total('actriz'),lente:total('lente'),rasante:total('rasante'),
   lente_cerca:total('lente_cerca'),libre: min('min_libre'),distancia:min('min_cuerpo'),camara:min('min_lente'),salto:max('salto_max'),saltos:pp.filter(t=>t.salto_max>.56).map(q=>q.i)}
}
function paseo(dir,libre,suave,pitch,zoom,run=false){
 const inicio=dir>0?71.34:86.62,fin=dir>0?86.62:71.34
 const e=libre?-.37:0
 const w=crear(pos(inicio,e),pos(fin,e),pitch,zoom)
 const r=registrar({caso:'giro',marcha:libre?'libre':'guia',dir,pitch,zoom,suave,run},w)
 if(!libre)w.startWalk(hill,dir,1.65,fin)
 const ang=w.data.yaw
 for(let j=0;j<1550;j++){
   const delta=dir*2*Math.PI*dt/3.8
   const vi={turn:delta/dt,look:true}
   if(libre){vi.x=Math.sin(ang-w.data.yaw-delta);vi.y=Math.cos(ang-w.data.yaw-delta);vi.run=run}
   w.step(dt,vi);r.medir()
   if(libre?(pk(w.data.p)-fin)*dir>=0:!w.follow)break
 }
 r.fin(libre?(pk(w.data.p)-fin)*dir>=0:w.info.startsWith("Fin"))
}
if(extra){
 for(const dir of [1,-1])for(const libre of [false,true])for(const suave of [false,true]){
  for(const pitch of [-.42,.225,1.05])paseo(dir,libre,suave,pitch,3.65)
  if(libre)paseo(dir,libre,suave,-.42,5.9,true)
 }
}else{
for(const dir of [1,-1]){
 const vars=rapido?[[.225,3.65],[-.42,3.65]]:[[.225,3.65],[-.42,3.65],[1.05,3.65],[.225,3.65,true],[.225,3.65,false,true],[-.42,5.9],[1.05,5.9],[-.42,1.15]]
 for(const v of vars)if(!critico||(dir<0&&v[0]===-.42&&v[1]>1.17))guia(dir,...v)
}
console.log('marcha',modo,infoBloque('marcha'))
for (const s of (rapido?[75,80,83]:[71.5,75,77.6,79.5,81.5,83.5,85.1])){
 for(const e of (rapido?[0]:[0.,-.59]))for(const pitch of (rapido?[-.42,.225]:[-.42,0,.225,1.05]))girar(s,e,pitch,3.65,e<0?-1:1)
 if(!rapido)for(const zoom of [1.15,5.9])for(const pitch of [-.42,1.05])girar(s,0,pitch,zoom)
}
}
const rendimiento={}
for(const [k,q] of Object.entries(tiempos)){
 if(!q.length)continue
 q.sort((a,b)=>a-b)
 const pc=t=>red(q[Math.round(t*(q.length-1))])
 rendimiento[k]={n:q.length,tiempo_us:[pc(.5),pc(.95),pc(.99)],media_us:red(q.reduce((s,n)=>s+n,0)/q.length)}
}
const cr=cruces(),res={modo,rapido,rendimiento,sumas,hz:C.simulacionHz,radio:C.radioElvira,marcha:infoBloque('marcha'),giro:infoBloque('giro'),cruces:cr,pruebas}
console.log('giro',modo,res.giro,'cruces',cr)
console.log(rendimiento)
const nom=join(process.env.SALIDA||R,'Camaras_'+modo+(extra?'_adicional':rapido?'_breve':critico?'_criticos':''))
write(nom+'.json',JSON.stringify(res,null,1))
write(nom+'.json.gz',gzipSync(JSON.stringify(datos)))
