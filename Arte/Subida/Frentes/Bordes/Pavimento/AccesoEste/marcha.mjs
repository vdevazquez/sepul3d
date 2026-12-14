// Prueba de cuatro montajes en procesos separados. Todas las sustituciones ocurren en memoria.
import {createHash} from 'node:crypto'
import {spawnSync} from 'node:child_process'
import {registerHooks} from 'node:module'
import {fileURLToPath} from 'node:url'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const archivo=p=>new URL(p,import.meta.url)
const bytes=p=>readFileSync(archivo(p)),leer=p=>JSON.parse(bytes(p)),sha=p=>createHash('sha256').update(bytes(p)).digest('hex')
const dir='../../../../../../PrototipoWeb/',geo=dir+'geo.js',motor=dir+'motor.js',borde=dir+'borde.js'
const mode=process.argv.find(a=>['base','rasante','seis','ambos'].includes(a))
const piezas=leer('Prismas_estudio.json'),reserva=leer('Reserva_estudio.json')
const esc=leer('Encaje_estudio.json'),ra=leer('Rasante_estudio.json'),retal={celdas:[...ra.celdas,...esc.celdas]},prueba=leer('../OpticaPuertas/Geometria.json')
const fuentes=Object.fromEntries([geo,motor,borde,dir+'control.json',dir+'contornos.json','Encaje_estudio.json','Rasante_estudio.json','Prismas_estudio.json','Reserva_estudio.json','../OpticaPuertas/Geometria.json'].map(f=>[f,sha(f)]))
const clave='Levante'
if(!mode){
 const resultados={node:process.version,fuentes,alcance:'Simulación del motor, sin activar en el juego. Todos los recorridos de prueba adicionales a la Subida se ensayan a pie en el laboratorio.'}
 for(const m of ['base','rasante','seis','ambos']){
  const caso=spawnSync(process.execPath,[fileURLToPath(import.meta.url),m],{encoding:'utf8',maxBuffer:32*1024*1024})
  if(caso.status!==0)throw Error(caso.stderr)
  const d=JSON.parse(caso.stdout)
  resultados[m]=d
  console.log(m,d.fallo,d.cambios,d.rastreo)
  for(const t of d.guiadas)console.log(t.ruta,t.sentido,t.camara,t.fin,t.contactos,t.saltoMax,t.distanciaMin,t.obstaculoSalida,t.obstaculoCamara)
 }
 for(const m of ['rasante','seis','ambos']){
  const dif=resultados[m].guiadas.filter((t,j)=>t.huella!==resultados.base.guiadas[j].huella)
  resultados[m].variaciones=dif.map(t=>[t.ruta,t.sentido,t.camara])
  console.log('Distintas',m,dif.length)
 }
 for(const [f,h] of Object.entries(fuentes))assert.equal(h,sha(f))
 for(const m of ['rasante','seis','ambos'])assert(resultados[m].guiadas.every((t,j)=>t.pie===resultados.base.guiadas[j].pie))
 if(process.argv.includes('--guardar'))writeFileSync(archivo('Marcha.json'),JSON.stringify(resultados,null,1)+'\n')
 if(process.argv.includes('--contrastar')){
  const anterior=leer('Marcha.json')
  for(const modo of ['base','rasante','seis','ambos'])assert.deepEqual(resultados[modo].guiadas,anterior[modo].guiadas)
  const c=spawnSync(process.execPath,[fileURLToPath(import.meta.url),'ambos','--nativo'],{encoding:'utf8',maxBuffer:32*1024*1024})
  if(c.status!==0)throw Error(c.stderr)
  const {variaciones,...prueba}=resultados.ambos
  assert.deepEqual(JSON.parse(c.stdout),prueba)
  writeFileSync(archivo('Marcha_activa.json'),JSON.stringify({fuentes,node:process.version,nativo_igual:true,marchas:48,marchas_nativas:12},null,1)+'\n')
 }

 process.exit(0)
}
const usarTerreno=mode==='rasante'||mode==='ambos',usarSeis=mode==='seis'||mode==='ambos'
const hooks=registerHooks({load(path,context,next){
 const r=next(path,context)
 if(process.argv.includes('--nativo'))return r
 if(path===archivo(borde).href){
  const src=Buffer.from(r.source).toString(),key=/const piezas=(\[[^\n]*?\])\n/
  assert(key.test(src))
  const reserva='const piezas='
  return {...r,source:src.replace(key,(_,a)=>{
   const sin=a.slice(1,-1).split(',').filter(q=>!['levante','encaje'].includes(q.trim()))
   return reserva+'['+sin.join(',')+']'+(usarTerreno?'.concat('+JSON.stringify([ra,esc])+')':'')+'\n'
  })}
 }
 if(path===archivo(geo).href){
  const src=Buffer.from(r.source).toString(),key='contornos.forEach('
  assert(src.includes(key))
  const t='contornos.splice(0,contornos.length,...contornos.filter(c=>c.id!=="Levante"),...'+JSON.stringify(usarSeis?piezas.map(p=>({...p,id:clave})):[])+')\n'
  return {...r,source:src.replace(key,t+key)}
 }
 return r
}})
const {World,spawn,C,bearing}=await import(motor)
const {height,wall,path,roads,arranqueSubida,dist,move,hill,invadido,cuadricula}=await import(geo)
const {bordeCells,bordeZ}=await import(borde)
hooks.deregister()
const [o,t,n]=prueba.ejes.E,se=(p)=>[t,n].map(h=>(p[0]-o[0])*h[0]+(p[1]-o[1])*h[1]),xy=(s,e)=>o.map((c,i)=>c+t[i]*s+n[i]*e)
const dt=1/C.simulacionHz,r=C.radioElvira,red=x=>+x.toFixed(6)
const ruta=id=>roads.find(q=>+q[5]===id)[2]
const lines={subida:hill,portico:path(ruta(222653974).slice(2,5))}
const dentro=(p,poly)=>{
 let inside=false
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
  const a=poly[i],b=poly[j]
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside
 }
 return inside
}
const distancia=(p,a,b)=>{
 const dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
 return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
}
const dO=(p,poly)=>dentro(p,poly)?0:Math.min(...poly.map((a,j)=>distancia(p,a,poly[(j+1)%poly.length])))
const dEsc=p=>dO(p,reserva.frente_xy)
const guia=(ruta,sentido,camara)=>{
 const first=camara==='ojos',low=camara==='suave',l=lines[ruta],ida=sentido===1,ini=ida?0:l.length
 const st=spawn()
 st.lab=true;st.entry=-1;st.p=l===hill?(ida?arranqueSubida.slice():hill.at(hill.length-.3)):l.at(ini)
 st.yaw=st.a=l===hill&&ida?-1.145:bearing(st.p,l.at(ini+2*sentido))
 const w=new World(st);assert(w.configure(false,true));w.updateNPCs();w.startWalk(l,sentido)
 let fin=false,pasos=0,contactos=0,distanciaMin=Infinity,saltoMax=0,diferenciaZ=0,obstaculoCamara=0,obstaculoSalida=0,infraccion=0,origen=null,final=null
 let prev,altura=height(w.data.p)
 const control=createHash('sha256'),vistas=[],paso=createHash('sha256'),hist=[]
 for(let j=0;j<8500;j++){
  w.step(dt)
  const p=[...w.data.p],cam=w.camera(dt,first,low),zh=height(p),c=[...cam.position]
  const a=dEsc(p);distanciaMin=Math.min(distanciaMin,a)
  if(wall(p,r-.0005,true))contactos++
  if(wall(c,.12,true,cam.z)||cam.z<height(c)+.12)obstaculoCamara++
  const m=l.near(p).m
  if(prev)saltoMax=Math.max(saltoMax,Math.hypot(dist(c,prev.position),cam.z-prev.z))
  diferenciaZ=Math.max(diferenciaZ,Math.abs(zh-altura))
  if(dentro(p,reserva.reserva_xy))infraccion++
  const muestra=[...p,zh,...c,cam.z,cam.yaw,cam.pitch]
  control.update(JSON.stringify(muestra));paso.update(JSON.stringify(muestra.slice(0,3)))
  pasos++;prev={position:c,z:cam.z};altura=zh
  {
   const pk=ruta==='subida'?l.length-m:m
   if((ruta==='subida'?pk<2.:pk<19.)&&(!(j%8)||!w.follow)){
    vistas.push({m:red(m),p:p.map(red),pose:[...c,cam.z,cam.yaw,cam.pitch].map(red),hombro:cam.shoulder})
   }
  }
  hist.push([p,c,cam.z])
  if(!w.follow){fin=w.info.startsWith('Fin');break}
 }
 for(const [p,c,z] of hist.slice(-30))if(wall(c,.12,true,z)||z<height(c)+.12)obstaculoSalida++
 return {ruta,sentido,camara,fin,pasos,contactos,obstaculoSalida,obstaculoCamara,infraccion,distanciaMin:red(distanciaMin),saltoMax:red(saltoMax),diferenciaZ:red(diferenciaZ),huella:control.digest('hex'),pie:paso.digest('hex'),vistas}
}
const guiadas=[]
for(const d of [1,-1])for(const ruta of Object.keys(lines))for(const cam of ['ojos','normal','suave'])guiadas.push(guia(ruta,d,cam))
const fallo=guiadas.filter(t=>!t.fin||t.contactos||t.infraccion||t.obstaculoCamara).length
const cambios={consultas:0,tocadas:0,maximo:0,celdas:retal.celdas.length}
for(const [i,j]of retal.celdas){
 assert.equal(bordeCells.has(i*1000+j),usarTerreno)
 for(let u=0;u<25;u++)for(let v=0;v<25;v++){
  const p=[.5*j-152.5+.02*v,152.5-.5*i-.02*u],z=height(p)
  assert(Number.isFinite(z))
  if(usarTerreno)assert.equal(z,bordeZ(...p))
  const delta=Math.abs(z-cuadricula(p))
  if(delta>.00001)cambios.tocadas++
  cambios.consultas++;cambios.maximo=Math.max(cambios.maximo,red(delta))
 }
}
const rastreo={frontal:0,lateral:0,desde_borde:0,pasos:0,contactos:0,entrada:0,invasion:0,margen_min:Infinity}
function avanzar(a,b,nombre){
 if(wall(a,r,true)||dEsc(a)<r||dentro(a,reserva.reserva_xy))return
 rastreo[nombre]++
 let p=a
 for(let j=0;j<200;j++){
  const d=dist(p,b)
  if(d<.00001)break
  const q=p.map((u,i)=>u+(b[i]-u)*Math.min(1,.07/d))
  const k=move(p,q,r,true)
  if(dist(k,p)<.00001)break
  rastreo.pasos++
  if(wall(k,r-.0005,true))rastreo.contactos++
  if(dentro(k,reserva.bolsa_xy)){rastreo.entrada++;break}
  if(dentro(k,reserva.frente_xy)){rastreo.invasion++;break}
  rastreo.margen_min=Math.min(rastreo.margen_min,red(dEsc(k)))
  p=k
 }
}
for(let j=0;j<=120;j++){
 const s=-2.10+j*.046
 avanzar(xy(s,4.65),xy(s,.085),'frontal')
}
for(let j=0;j<=48;j++){
 const e=.35+j*.055
 avanzar(xy(-2.85,e),xy(3.1,e),'lateral')
}
for(let j=0;j<360;j++){
 const t=j*Math.PI/180
 avanzar(xy(.65+3.1*Math.cos(t),1.32+3.1*Math.sin(t)),xy(.65,.97),'desde_borde')
}
const guardado={paso:.01,candidatas:0,ya_excluidas:0,en_obra:0,entre_muros:0,debajo_o_delante:0,sin_descartar:0}
for(let a=-220;a<365;a++)for(let b=-5;b<270;b++){
 const p=xy(a/100,b/100)
 if(!dentro(p,reserva.reserva_xy))continue
 guardado.candidatas++
 const w=wall(p,r,true),u=invadido(p,r)
 if(w&&w.id!==clave){guardado.ya_excluidas++;continue}
 if(dentro(p,reserva.frente_xy))guardado.en_obra++
 else guardado.entre_muros++
 if(u||w)guardado.debajo_o_delante++
 else guardado.sin_descartar++
}
if(usarSeis){
 assert.equal(rastreo.entrada,0);assert.equal(rastreo.invasion,0)
}
writeFileSync(1,JSON.stringify({fallo,cambios,rastreo,guardado,guiadas}))
