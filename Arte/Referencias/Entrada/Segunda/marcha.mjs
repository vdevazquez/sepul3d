/**
 * Prueba separada del terreno ante 0490. Node 24, sin interfaz gráfica.
 * Se ensayan las funciones de movimiento efectivas del prototipo. Solo se sustituyen datos en memoria.
 */
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {registerHooks} from 'node:module'
import assert from 'node:assert/strict'
const url=x=>new URL(x,import.meta.url), raw=x=>readFileSync(url(x)), read=x=>JSON.parse(raw(x))
const sha=x=>createHash('sha256').update(raw(x)).digest('hex')
const web='../../../../PrototipoWeb/', dem='../../../Nube/suelo2025.json', perfil='../../../Precision/Fueros/Oeste/mobiliario_fuerosoeste.json'
const contornos=web+'contornos.json', esquina='../../../Geometria/Portales/Ladera/Nodos_prueba.json'
const estrecha=esquina.replace('Nodos_prueba','Nodos_estrecha')
const archivos=[dem,perfil,esquina,estrecha,'Nodos_prueba.json','marcha.mjs',...['borde.js','motor.js','geo.js','mision.js','control.json','contornos.json','contactoMula.js','transeuntes.js','continuidad.js'].map(f=>web+f)]
const hashes=Object.fromEntries(archivos.map(k=>[k,sha(k)]))
const nd=read('Nodos_prueba.json')
assert.equal(hashes[dem],nd.sha256_suelo_base)
const r=x=>Number(x.toFixed(6))
const fields=read(contornos)
const control=[...fields.filter(i=>i.id!=='FuerosOeste'),...read(perfil)]
async function carga(id,variant,pretil){
  const h=read(dem), cambios=[]
  const extra=variant===4?read(estrecha):variant===3?read(esquina):null
  if(extra)assert.equal(extra.sha256_suelo_base,nd.sha256_suelo_base)
  const nodos=nd.nodos.concat(extra?.nodos??[])
  assert.equal(new Set(nodos.map(([i,j])=>i*1000+j)).size,nodos.length)
  if(variant)for(const [i,j,z,z1]of nodos){
    assert(Math.abs(h[i][j]-z)<1e-6)
    h[i][j]=variant===2?Math.round(z1*100)/100:z1
    cambios.push([j/2-152.5,152.5-i/2,h[i][j]])
  }
  // Las URL especiales corresponden únicamente a este proceso. El lector real sigue siendo el del juego.
  const sufijo='?control-calzada-'+id, temporal=new Map([[url(dem).href,h],[url(contornos).href,pretil?control:fields]])
  const activas=new Set()
  const hook=registerHooks({
    resolve(nombre,ctx,next){
      const m=next(nombre,ctx)
      if(!ctx.parentURL?.endsWith(sufijo))return m
      if(temporal.has(m.url)||m.url.endsWith('.js')&&m.url.startsWith(url(web).href))return {...m,url:m.url+sufijo}
      return m
    },
    load(actual,ctx,next){
      if(actual.endsWith(sufijo)&&temporal.has(actual.slice(0,-sufijo.length))){
        const ref=actual.slice(0,-sufijo.length)
        activas.add(ref)
        return {format:'json',source:JSON.stringify(temporal.get(ref)),shortCircuit:true}
      }
      return next(actual,ctx)
    }
  })
  try{
    const mod=await Promise.all(['geo','motor','mision','borde'].map(k=>import(web+k+'.js'+sufijo)))
    const m=Object.assign({},...mod)
    assert.equal(activas.size,2)
    assert(m.usarNube)
    for(const [x,y,alt]of cambios){
      assert(Math.abs(m.height([x,y])-alt)<1e-7)
      const i=(152.5-y)*2,j=(152.5+x)*2
      for(const u of [i-1,i])for(const v of [j-1,j])assert(!m.bordeCells.has(u*1000+v))
    }
    return m
  }finally{hook.deregister()}
}
function guia(m,delta){
 const eje=m.roads.find(x=>x[5]==='35913295')[2].filter(([x,y])=>x>=-63&&x<=-24&&y>-69)
 assert.equal(eje.length,3)
 const t=eje.slice(1).map((p,i)=>[(eje[i][1]-p[1])/m.dist(p,eje[i]),(p[0]-eje[i][0])/m.dist(p,eje[i])])
 const n=[t[0],t[0].map((x,i)=>(x+t[1][i])/(1+t[0][0]*t[1][0]+t[0][1]*t[1][1])),t[1]]
 return m.path(eje.map((p,i)=>p.map((x,j)=>x+delta*n[i][j])))
}
function p95(v){
 if(!v.length)return 0
 v.sort((a,b)=>a-b)
 return r(v[Math.floor(.95*(v.length-1))])
}
function franja(m,distancia,igual){
 const pol=m.parts[490][1][0],a=pol[7],b=pol[6],W=m.dist(a,b)
 const t=[(b[0]-a[0])/W,(b[1]-a[1])/W]
 const at=u=>[a[0]+t[0]*u+t[1]*distancia,a[1]+t[1]*u-t[0]*distancia]
 return igual?m.path([at(-5.72),at(W+4.67)]):m.path([at(-3.25),at(W+2.2)])
}
function uno(m,sentido,lateral,modo,first=false,especial=false,igual=false){
 const l=especial?franja(m,lateral,igual):guia(m,lateral),d=m.spawn(),dt=1/m.C.simulacionHz
 const speed=m.C[modo]
 const carga=modo==='cargada',desde=sentido===1?2.65:l.length-2.65,hasta=sentido===1?l.length-(igual?2.65:.18):(igual?2.65:.18)
 if(carga){
   for(const s of 'martin.permiso corral.marca martin.confesion sol.pacto mula.tomar corral.cargarS1 corral.cargarS2'.split(' ')){
     const a=m.actuar(d.s,...s.split('.'),{mulaCerca:true})
     assert(a.ok,s)
   }
 }
 d.lab=true;d.entry=-1;d.p=l.at(desde);d.a=d.yaw=m.bearing(d.p,l.at(desde+.28*sentido))
 if(carga){d.m=l.at(desde-2.08*sentido);d.ma=d.a}
 const w=new m.World(d)
 assert(w.configure(false,true))
 w.startWalk(l,sentido,speed,hasta)
 const resultado={especial,igual,sentido:sentido>0?'este':'oeste',lateral,modo,first,ruta_m:r(Math.abs(hasta-desde)),velocidad_pedida:speed,
    n:0,paradas:0,pared:0,mula_pared:0,camara_pared:0,camara_suelo:0,camara_hombro:0,
    recorrido_m:0,maximo_desvio:0,maximo_paso_z:0,maximo_pendiente:0,min_suelo_camara:100,max_paso_z_camara:0,
    max_paso_z_mula:0,carga_dist_max:0,ventanas:{}}
 const grad=[],subida=[],ojos=[]
 for(let i=0;i<2500&&w.follow;i++){
    const a=d.p.slice(),animal=d.m.slice()
    w.step(dt)
    const cam=w.camera(dt,first)
    let k=m.dist(a,d.p),dz=m.height(d.p)-m.height(a),dcam=cam.z-m.height(cam.position)
    const pen=k>.00025?Math.abs(dz)/k:0
    if(k<.0002&&w.follow){resultado.paradas++;resultado.primera_parada??=d.p.map(r)}
    if(m.wall(d.p,m.C.radioElvira-.0005,true))resultado.pared++
    if(m.wall(cam.position,.185,true,cam.z))resultado.camara_pared++
    if(cam.shoulder)resultado.camara_hombro++
    if(dcam<.1999)resultado.camara_suelo++
    if(carga){
      if(m.wall(d.m,m.C.radioMula-.0005,true))resultado.mula_pared++
      resultado.max_paso_z_mula=Math.max(resultado.max_paso_z_mula,Math.abs(m.height(d.m)-m.height(animal)))
      resultado.carga_dist_max=Math.max(resultado.carga_dist_max,m.dist(d.p,d.m))
    }
    const dh=ojos.length?Math.abs(cam.z-ojos.at(-1)):0
    ojos.push(cam.z);grad.push(pen);subida.push(Math.abs(dz))
    resultado.recorrido_m+=k
    resultado.maximo_desvio=Math.max(resultado.maximo_desvio,l.near(d.p).d)
    if(Math.abs(dz)>resultado.maximo_paso_z)resultado.max_salto_xy=[a.map(r),d.p.map(r)]
    resultado.maximo_paso_z=Math.max(resultado.maximo_paso_z,Math.abs(dz))
    resultado.maximo_pendiente=Math.max(resultado.maximo_pendiente,pen)
    resultado.min_suelo_camara=Math.min(resultado.min_suelo_camara,dcam)
    resultado.max_paso_z_camara=Math.max(resultado.max_paso_z_camara,dh)
    const x=d.p[0]
    const zona=x<-57?'oeste':x<-54?'esquina':x<-49.6?'union_oeste':x<-37.25?'porton':x<-33.5?'union_este':'este'
    let f=resultado.ventanas[zona]??={n:0,salto:0,gradiente:0,camara:0}
    f.n++
    f.salto=Math.max(f.salto,r(Math.abs(dz)));f.gradiente=Math.max(f.gradiente,r(pen));f.camara=Math.max(f.camara,r(dh))
    resultado.n++
 }
 resultado.llega=m.dist(l.at(hasta),d.p)<.19
 resultado.extremos=[l.at(desde).map(r),l.at(hasta).map(r)]
 resultado.restante=m.dist(l.at(hasta),d.p)
 resultado.p95_pendiente=p95(grad);resultado.p95_paso_z=p95(subida)
 if(carga)assert.equal(w.state.carga,2)
 for(const k in resultado)if(typeof resultado[k]==='number')resultado[k]=r(resultado[k])
 return resultado
}
function resumen(v){
 const max=k=>Math.max(...v.map(j=>j[k])),count=k=>v.reduce((s,j)=>s+j[k],0)
 const ventanas={}
 for(const k of ['esquina','union_oeste','porton','union_este']){
   const filas=v.flatMap(j=>j.ventanas[k]||[])
   const d=g=>filas.length?Math.max(...filas.map(j=>j[g])):null
   ventanas[k]={pendiente_max:d('gradiente'),paso_z_max:d('salto'),camara_z_max:d('camara')}
 }
 return {intentos:v.length,llegan:v.filter(x=>x.llega).length,fotogramas:count('n'),paradas:count('paradas'),contactos:count('pared'),mula:count('mula_pared'),
    camara_pared:count('camara_pared'),camara_suelo:count('camara_suelo'),minimo_suelo:Math.min(...v.map(j=>j.min_suelo_camara)),
    pendiente_max:max('maximo_pendiente'),max_paso_z_m:max('maximo_paso_z'),camara_paso_z_m:max('max_paso_z_camara'),
    mula_paso_z_m:max('max_paso_z_mula'),desvio_maximo_m:max('maximo_desvio'),ventanas}
}
const prueba=process.argv.includes('--breve')
const informe={fecha:'2026-12-14',node:process.version,simulacion_hz:60,sha256:hashes,escenarios:{},
  aviso:'Pruebas reversibles en memoria de World y de su cámara. No son tiempos de GPU ni verifican apoyos puntuales del esqueleto. Recorrido desplazado a Los Fueros para el ensayo.',
  via_OSM:35913295,frente:'Prueba adicional paralela al paño F0490/6, con lateral igual a la distancia exterior entre 0,95 y 2,55 m. La cámara sigue a la jugadora.',entorno:'Laboratorio con árboles, sin vehículos. Tres trayectorias por sentido a −0,60, 0 y 0,60 m. Cámara normal y a pie. Andar, correr y llevar la mula con la carga completa.'}
for(const [nombre,k,pretil]of [['partida',0,false],['propuesta',1,false],['cuantizado_cm',2,false],['con_pretil_occidental',1,true],['esquina_y_porton',3,true],['estrecha_y_porton',4,true]]){
 const m=await carga(nombre,k,pretil)
 const registros=[]
 for(const lateral of (prueba?[0]:[-.60,0,.60]))for(const sentido of [-1,1])for(const modo of ['andar','correr','cargada'])for(const f of (prueba?[false]:[false,true])){
   registros.push(uno(m,sentido,lateral,modo,f))
 }
 const res=resumen(registros)
 const tangentes=[]
 if(!prueba&&[0,1,3,4].includes(k)&&!(k===1&&pretil)){
    for(const d of [.95,1.25,1.65,2.10,2.55])for(const sentido of [-1,1])for(const modo of ['andar','correr','cargada'])tangentes.push(uno(m,sentido,d,modo,false,true))
 }
 const iguales=[]
 if(!prueba&&[0,1,4].includes(k)&&!(k===1&&pretil)){
   for(const lateral of [-.60,0,.60])for(const sentido of [-1,1])for(const modo of ['andar','correr','cargada'])iguales.push(uno(m,sentido,lateral,modo,false,false,true))
   for(const lateral of [.95,1.25,1.65,2.10,2.55])for(const sentido of [-1,1])for(const modo of ['andar','correr','cargada'])iguales.push(uno(m,sentido,lateral,modo,false,true,true))
 }
 informe.escenarios[nombre]={resumen:res,registros,...(tangentes.length?{frente:{resumen:resumen(tangentes),registros:tangentes}}:{}),
   ...(iguales.length?{simetrica:{resumen:resumen(iguales),registros:iguales}}:{})}
 console.log(nombre,res.intentos,res.llegan,res.contactos,res.mula,res.camara_pared,res.camara_suelo,res.max_paso_z_m,res.ventanas.porton)
 if(prueba)console.log(registros.filter(j=>!j.llega).map(j=>[j.sentido,j.modo,j.restante]))
}
for(const f of archivos)assert.equal(sha(f),hashes[f])
if(!prueba&&process.argv.includes('--guardar'))writeFileSync(url('Marcha.json'),JSON.stringify(informe,null,1)+'\n')
