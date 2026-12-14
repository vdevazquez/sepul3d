// Compara la misma marcha en tres montajes independientes. Los controles en memoria no tocan la partida.
import {spawnSync} from 'node:child_process'
import {registerHooks} from 'node:module'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import info from './control_pretil.json' with {type:'json'}
import data from './medicion_pretil.json' with {type:'json'}
import patch from './PiePretil.json' with {type:'json'}
import objeto from './mobiliario_pretil.json' with {type:'json'}
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const dir='../../PrototipoWeb/',borde=dir+'borde.js',geo=dir+'geo.js',cont=dir+'contornos.json',motor=dir+'motor.js'
const sources=['./PiePretil.json','./mobiliario_pretil.json','./control_pretil.json','./medicion_pretil.json','../Nube/suelo2025.json',borde,geo,cont,motor,dir+'control.json']
const sha=Object.fromEntries(sources.map(t=>[t,hash(t)]))
const previo='anterior',candidato='propuesta',nativo='integrado'
const modo=process.argv.find(u=>[previo,candidato,nativo].includes(u))
const activo=file(borde).toString('utf8').includes('PiePretil.json')&&JSON.parse(file(cont)).filter(t=>t.id==='Pretil').length===objeto.length
const raw=process.argv.includes('--filas')
const camaraExperimental=process.argv.includes('--camara-anterior')
if(!modo){
 const ensayo=(which,flags=[])=>{
  const result=spawnSync(process.execPath,[fileURLToPath(import.meta.url),which,...flags,...(raw?['--filas']:[])],{encoding:'utf8',maxBuffer:24*1024*1024})
  if(result.status!==0)throw Error(result.stderr+'\n'+result.stdout.slice(-600))
  return JSON.parse(result.stdout)
 }
 const out={node:process.version,sha,metodo:'Procesos separados para el motor anterior, la geometría candidata y la consulta directa cuando está integrada. Los dos primeros montajes cambian en memoria solo la presencia de PiePretil y sus contornos. Se usan World.step y World.camera a 60 Hz. Los recorridos de control fuera de la Subida siguen los ejes o muestrean franjas libres, sin incorporarlos a la guía de juego.'}
 if(raw){
  const res=ensayo(activo?nativo:candidato);writeFileSync(1,JSON.stringify(res));process.exit(0)
 }
 out.anterior=ensayo(previo);out.propuesta=ensayo(candidato)
 out.integrado=activo
 if(activo&&file(motor).toString().includes("wall(d.p,2,d.lab)?.id==='Pretil'")){
  const q=ensayo(candidato,['--camara-anterior'])
  const tiempos=a=>({n:a.length,pasos:a.reduce((k,v)=>k+v.pasos,0),desplazamiento_max_camara_m:Math.max(...a.map(v=>v.salto_camara_max_m)),contactos:a.reduce((k,v)=>k+v.contactos,0)})
  out.transicion_camara={antes:tiempos(q.manuales),actual:tiempos(out.propuesta.manuales.filter(a=>a.e>0))}
 }
 if(activo){
  const real=ensayo(nativo)
  assert.deepEqual(real,out.propuesta)
  out.coinciden_marchas_y_consultas=true
 }
 for(const v of sources)assert.equal(hash(v),sha[v])
 for(const k of ['anterior','propuesta']){
  const {guiadas,manuales,...res}=out[k];console.log(k,res)
  console.log('guías',guiadas.map(g=>[g.linea,g.sentido,g.suave,g.fin,g.salto_camara_max_m,g.salto_z_max_m,g.contactos,g.hombro]))
  console.log('incidentes',manuales.filter(g=>!g.fin||g.contactos||g.margen_camara).map(g=>[g.linea,g.e,g.sentido,g.carrera,g.fin,g.contactos,g.margen_camara,g.posicion_final]))
 }
 if(process.argv.includes('--guardar'))writeFileSync(url('./prueba_pretil.json'),JSON.stringify(out,null,2)+'\n')
 assert.equal(out.propuesta.cruces_no_detenidos,0)
 assert.equal(out.propuesta.contactos_durante_cruce,0)
 assert.equal(out.propuesta.contactos+out.propuesta.margen_camara,0)
 assert(out.propuesta.manuales.every(v=>v.fin))
 assert(out.propuesta.guiadas.filter(v=>v.linea!=='escalera_lateral').every(v=>v.fin))
 process.exit(0)
}
let hooks
if(modo!==nativo){
 hooks=registerHooks({load(path,context,next){
  const res=next(path,context)
  if(camaraExperimental&&modo===candidato&&path===url(motor).href){
   const src=Buffer.from(res.source).toString('utf8')
   const key="const cerca=shoulder&&!first&&(this.follow?.line===access||wall(d.p,2,d.lab)?.id==='Pretil')"
   assert(src.includes(key),'El motor de cámara ha cambiado')
   return {...res,source:src.replace(key,"const cerca=shoulder&&!first&&this.follow?.line===access")}
  }
  if(path===url(borde).href){
   let src=Buffer.from(res.source).toString('utf8')
   const key=/const piezas=(\[[^\n]*?\])\n/
   assert(key.test(src),'Revisar el catálogo de piezas de terreno')
   src=src.replace(key,(_,all)=>'const piezas='+all+'.filter(x=>x.celdas.length!=='+patch.celdas.length+'||x.vertices.length!=='+patch.vertices.length+')'+(modo===candidato?'.concat(['+JSON.stringify(patch)+'])':'')+'\n')
   return {...res,source:src}
  }
  if(path===url(geo).href){
   let src=Buffer.from(res.source).toString('utf8')
   const key='contornos.forEach('
   assert(src.includes(key),'Revisar la declaración de contornos')
   const initial='contornos.splice(0,contornos.length,...contornos.filter(e=>e.id!=="Pretil"),...'+(modo===candidato?JSON.stringify(objeto.map(r=>({...r,id:'Pretil'}))):'[]')+')\n'
   return {...res,source:src.replace(key,initial+key)}
  }
  return res
 }})
}
const {World,spawn,C,bearing}=await import(motor)
const {hill,height,wall,path,roads,arranqueSubida,dist,move}=await import(geo)
const {bordeCells,bordeZ}=await import(borde)
if(hooks)hooks.deregister()
const dt=1/C.simulacionHz
const {P,T,N}=data
const v=(s,e)=>P.map((p,i)=>p+T[i]*s+N[i]*(e+Math.min(s,0)*info.retorno.coef_desvio))
const se=p=>{
 const s=(p[0]-P[0])*T[0]+(p[1]-P[1])*T[1]
 return [s,(p[0]-P[0])*N[0]+(p[1]-P[1])*N[1]-info.retorno.coef_desvio*Math.min(s,0)]
}
const round=v=>+v.toFixed(7)
const route=id=>roads.find(d=>+d[5]===id)[2]
const alto=path(route(222653974).slice(2,5)),bajo=path(route(292739246).slice(0,3))
const lines={Subida:hill,portico:alto,escalera_lateral:bajo}
const coords=[],tall=process.argv.includes('--filas')
const checksum=createHash('sha256'),buf=Buffer.alloc(8)
let consultas=0,parches=0
for(const [i,j] of patch.celdas){
 const has=bordeCells.has(i*1000+j)
 assert.equal(has,modo!==previo)
 if(has)parches++
 for(let a=0;a<25;a++)for(let b=0;b<25;b++){
  const x=j*.5-152.5+.02*a,y=152.5-i*.5-.02*b,z=height([x,y])
  assert(Number.isFinite(z))
  if(has)assert.equal(z,bordeZ(x,y))
  buf.writeDoubleLE(z);checksum.update(buf);consultas++
 }
}
function w0(p,q){
 const st=spawn()
 st.lab=true;st.entry=-1;st.p=p;st.yaw=st.a=bearing(p,q)
 const w=new World(st)
 assert(w.configure(false,true));w.updateNPCs()
 return w
}
function test(linea,sentido,suave,e=null,carrera=false){
 const guiada=e===null
 const [a,b]=linea==='retorno'?[-2.23,-.04]:[.16,32.10]
 const desde=sentido===1?a:b,hasta=sentido===1?b:a
 let w,line
 if(guiada){
  line=lines[linea]
  const p=line===hill?(sentido===1?arranqueSubida.slice():hill.at(hill.length-.30)):line.at(sentido===1?0:line.length)
  w=w0(p,line.at(sentido===1?2:line.length-2))
  if(line===hill&&sentido===1)w.data.a=w.data.yaw=-1.145
  w.startWalk(line,sentido)
 }else w=w0(v(desde,e),v(hasta,e))
 const data={linea,sentido,suave,e,carrera,fin:false,pasos:0,contactos:0,margen_camara:0,hombro:0,salto_camara_max_m:0,salto_z_max_m:0,pico_camara_s:0,posicion_final:null}
 let z=height(w.data.p),prev=null,k=0
 const list=[]
 for(let j=0;j<8000;j++){
  w.step(dt,guiada?{}:{y:1,run:carrera})
  const p=w.data.p,cam=w.camera(dt,false,suave),zh=height(p),[s,lat]=se(p)
  if(wall(p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z))data.contactos++
  if(cam.z<height(cam.position)+.12)data.margen_camara++
  if(cam.shoulder)data.hombro++
  data.salto_z_max_m=Math.max(data.salto_z_max_m,Math.abs(zh-z))
  if(prev){
   const d=Math.hypot(dist(prev.position,cam.position),cam.z-prev.z)
   if(d>data.salto_camara_max_m){data.salto_camara_max_m=d;data.pico_camara_s=round(s)}
  }
  data.pasos++;prev=cam;z=zh
  if(tall&&s>-10&&s<40)list.push([...p,zh,...cam.position,cam.z].map(round))
  if(guiada&&!w.follow){data.fin=w.info.startsWith('Fin');break}
  if(!guiada&&(hasta-s)*sentido<=0){data.fin=true;break}
  k=w.speed<.0001?k+1:0
  if(k>20)break
 }
 data.salto_z_max_m=round(data.salto_z_max_m);data.salto_camara_max_m=round(data.salto_camara_max_m)
 data.posicion_final=w.data.p.map(round)
 if(tall)coords.push({linea,sentido,suave,e,carrera,list})
 return data
}
const manuales=[],guiadas=[]
if(!process.argv.includes("--cruces"))for(const dir of [1,-1]){
 if(!camaraExperimental)for(const gentle of [false,true])for(const k of Object.keys(lines))guiadas.push(test(k,dir,gentle))
 for(const run of [false,true])for(const key of ['recta','retorno'])for(const e of [-.595,-.72,-.9,-1.08,.443,.57,.72,.90])if(!camaraExperimental||e>0)manuales.push(test(key,dir,false,e,run))
}
if(tall){writeFileSync(1,JSON.stringify(coords));process.exit(0)}
let cruces=0,saltos=0,stops=[],rodeos=0,impactos=0
for(let m=-23;m<323;m++)for(const d of [1,-1]){
 const s=m/10
 let p=v(s,d===1?-.82:.73),trace=[],cruza=false
 const dest=v(s,d===1?.73:-.82)
 for(let j=0;j<90;j++){
  const r=dist(dest,p)
  if(r<.0001)break
  // El paso de 5 cm comprueba la posición entre cada par de colisiones.
  const goal=p.map((q,i)=>q+(dest[i]-q)*Math.min(1,.05/r))
  const a=move(p,goal,C.radioElvira,true)
  const [u,e]=se(p),[U,E]=se(a)
  if(wall(a,C.radioElvira-.0005,true))impactos++
  if((e-info.centro_e_m)*(E-info.centro_e_m)<0){
   const corte=u+(U-u)*(info.centro_e_m-e)/(E-e)
   if(corte>info.retorno.desde_s&&corte<info.longitud_ensayo)cruza=true
   else rodeos++
  }
  if(dist(a,p)<1e-6)break
  if(modo!==previo)trace.push([round(U),round(E)])
  p=a
 }
 cruces++
 if(cruza){saltos++;if(modo!==previo)stops.push({s,d,trace})}
}
const all=guiadas.concat(manuales),sum=key=>all.reduce((a,t)=>a+t[key],0)
const res={hz:C.simulacionHz,coches:false,arboles:true,consultas,sha256_consultas_f64le:checksum.digest('hex'),celdas:parches,n:all.length,sin_acabar:all.filter(d=>!d.fin).length,pasos:sum('pasos'),contactos:sum('contactos'),margen_camara:sum('margen_camara'),hombro:sum('hombro'),cruces_transversales:cruces,cruces_no_detenidos:saltos,rodeos_por_extremos:rodeos,contactos_durante_cruce:impactos,incidencias:modo===previo?[]:stops,guiadas,manuales}
writeFileSync(1,JSON.stringify(res))
