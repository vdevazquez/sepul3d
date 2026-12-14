// Ejecutar con Node 24. Los dos perfiles solo se añaden al catálogo en memoria del proceso de prueba.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import info from '../medicion_desembarco.json' with {type:'json'}
import alto from './Tramo_alto.json' with {type:'json'}
import perfil2 from './Perfil_2.json' with {type:'json'}
import perfil3 from './Perfil_3.json' with {type:'json'}

const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const WEB='../../../PrototipoWeb/',borde=WEB+'borde.js',geo=WEB+'geo.js',motor=WEB+'motor.js'
const fuentes=['./Perfil_2.json','./Perfil_3.json','./Tramo_alto.json','../Desembarco.json','../PiePretil.json',
    '../medicion_desembarco.json','../../Nube/suelo2025.json',borde,geo,motor,WEB+'contornos.json',WEB+'control.json']
const sha=Object.fromEntries(fuentes.map(f=>[f,hash(f)]))
const casos={actual:null,dos:perfil2,tres:perfil3}
const primera=process.argv.includes('--primera')
const adjunto=primera?'Primera.json.gz':'Marchas.json.gz'
const informe=primera?'Prueba_primera.json':'Prueba_marcha.json'
const modo=process.argv[2]
const integrado=modo==='nativo'
if(!integrado&&file(borde).toString().includes('Perfil_2.json')){
  throw new Error('El perfil ya pertenece a la malla activa. Para repetir la comprobación ejecuta node verificar_nativo.mjs.')
}
const red=x=>+x.toFixed(7)
const cuant=(v,q)=>v.slice().sort((a,b)=>a-b)[Math.min(v.length-1,Math.floor(v.length*q))]
if(!integrado&&!Object.hasOwn(casos,modo)){
  const resultados={},listas={}
  for(const k of Object.keys(casos)){
    const run=spawnSync(process.execPath,[fileURLToPath(import.meta.url),k,...(primera?['--primera']:[])],{encoding:'utf8',maxBuffer:24*1024*1024})
    assert.equal(run.status,0,run.stderr)
    const {datos,filas}=JSON.parse(run.stdout)
    resultados[k]=datos
    listas[k]=filas
    console.log(k,JSON.stringify(datos.grupos))
  }
  for(const id of ['dos','tres']){
    const actual=listas.actual, nuevo=listas[id]
    assert.equal(actual.length,nuevo.length)
    let diferencias=0,maxPos=0,distintos=0
    for(let i=0;i<actual.length;i++){
      const a=actual[i],b=nuevo[i]
      if(a.completa!==b.completa)diferencias++
      maxPos=Math.max(maxPos,Math.hypot(a.final[0]-b.final[0],a.final[1]-b.final[1]))
      if(a.pasos!==b.pasos)distintos++
      if(['portico','lateral'].includes(a.clase))assert.deepEqual(a,b)
    }
    assert.equal(diferencias,0)
    resultados[id].respecto_actual={cambios_en_fin:diferencias,recorridos_con_pasos_distintos:distintos,
       cambio_posicion_final_max_m:red(maxPos),portico_y_lateral_identicos:true}
  }
  for(const f of fuentes)assert.equal(hash(f),sha[f])
  writeFileSync(url('./'+adjunto),gzipSync(JSON.stringify(listas),{level:9}))
  const out={node:process.version,fecha:'2026-12-14',sha256:sha,
    metodo:'Tres procesos de World.step a 60 Hz. El primero carga el juego actual. En los otros se añade temporalmente una pieza a la lista en memoria de borde.js antes de generar celdas, caras y colisiones. Pruebas a pie y con solicitud de carrera, ambos sentidos y dos cámaras. Vehículos desactivados y árboles activos. Se incluyen controles del pórtico y de la vía lateral.',
    observacion:'Tiempos transcurridos indicativos, con hardware compartido y sin renderizado. Cada paso comprende lógica, cámara e instrumentación. Ninguna prueba altera la partida.',
    primera_persona:primera,archivo:adjunto,sha256_marchas:hash('./'+adjunto),resultados}
  writeFileSync(url('./'+informe),JSON.stringify(out,null,1)+'\n')
  process.exit()
}
const patch=integrado?perfil2:casos[modo]
let hook
if(patch&&!integrado){
  hook=registerHooks({load(path,context,next){
    const res=next(path,context)
    if(path!==url(borde).href)return res
    const src=Buffer.from(res.source).toString('utf8')
    const key=/const piezas=(\[[^\n]*?\])\n/
    assert(key.test(src),'Revisar el catálogo compartido antes de repetir la prueba')
    return {...res,source:src.replace(key,(_,all)=>'const piezas='+all+'.concat(['+JSON.stringify(patch)+'])\n')}
  }})
}
const {World,spawn,C,bearing}=await import(motor)
const {hill,height,wall,path,roads,arranqueSubida,dist}=await import(geo)
const {bordeCells,bordeZ}=await import(borde)
if(hook)hook.deregister()
const dt=1/C.simulacionHz
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=info
const pos=(s,m)=>o.map((q,i)=>q+(s-L)*u[i]+m*v[i])
const pk=p=>L+p.reduce((t,y,i)=>t+(y-o[i])*u[i],0)
const lado=p=>p.reduce((t,y,i)=>t+(y-o[i])*v[i],0)
const route=id=>roads.find(d=>+d[5]===id)[2]
const lineas={Subida:hill,portico:path(route(222653974).slice(2,5)),lateral:path(route(292739246).slice(0,3))}
let consultas=0,centros=0,err=0,alturaMin=1e6,alturaMax=-1e6
for(const [i,j] of perfil2.celdas){
  assert.equal(bordeCells.has(i*1000+j),!!patch)
  for(let a=0;a<25;a++)for(let b=0;b<25;b++){
    const x=j*.5-152.5+.02*a,y=152.5-i*.5-.02*b,z=height([x,y])
    assert(Number.isFinite(z))
    if(patch)assert.equal(z,bordeZ(x,y))
    alturaMin=Math.min(alturaMin,z)
    alturaMax=Math.max(alturaMax,z)
    consultas++
  }
}
if(patch){
  const vertices=patch.vertices.map(q=>q.map(Math.fround))
  for(const [a,b,c] of patch.triangulos){
    const [x,y,z]=vertices[a].map((v,i)=>(v+vertices[b][i]+vertices[c][i])/3.)
    err=Math.max(err,Math.abs(height([x,y])-z))
    centros++
  }
  assert(err<1e-8)
}
function nuevo(p,q){
  const st=spawn()
  st.lab=true;st.entry=-1;st.p=p;st.yaw=st.a=bearing(p,q)
  const w=new World(st)
  assert(w.configure(false,true));w.updateNPCs()
  return w
}
function test(clase,sentido,suave,valor=null,carrera=false){
  const guiada=valor===null
  const transversal=clase==='cruce'
  let w,line,hasta
  if(guiada){
    line=lineas[clase]
    const p=line===hill?(sentido===1?arranqueSubida.slice():hill.at(hill.length-.30)):line.at(sentido===1?0:line.length)
    w=nuevo(p,line.at(sentido===1?2:line.length-2))
    if(line===hill&&sentido===1)w.data.a=w.data.yaw=-1.145
    w.startWalk(line,sentido)
  }else{
    const [x,y]=transversal?[-.50,2.50]:[77.25,88.10]
    const desde=sentido===1?x:y
    hasta=sentido===1?y:x
    w=transversal?nuevo(pos(valor,desde),pos(valor,hasta)):nuevo(pos(desde,valor),pos(hasta,valor))
  }
  const d={clase,sentido,suave,valor,carrera,completa:false,pasos:0,contactos:0,camara_baja:0,
      inversiones:0,delta_z:0,delta2_z:0,delta_camara:0,rms_delta_z:0,rms_delta2_z:0,final:null}
  let z=height(w.data.p),prev=null,dz0=null,stop=0
  for(let j=0;j<8000;j++){
    w.step(dt,guiada?{}:{y:1,run:carrera})
    const p=w.data.p,cam=w.camera(dt,primera,suave),zh=height(p),s=pk(p),e=lado(p)
    if(wall(p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z))d.contactos++
    if(cam.z<height(cam.position)+.12)d.camara_baja++
    if(primera){assert(cam.shoulder);assert(Math.abs(cam.z-zh-C.ojo)<1.e-6)}
    const dz=zh-z
    if(clase==='paralela'&&dz*sentido<-.00001)d.inversiones++
    d.delta_z=Math.max(d.delta_z,Math.abs(dz))
    d.rms_delta_z+=dz*dz
    if(prev){
      const dc=Math.hypot(dist(prev.position,cam.position),cam.z-prev.z)
      d.delta_camara=Math.max(d.delta_camara,dc)
      d.delta2_z=Math.max(d.delta2_z,Math.abs(dz-dz0))
      d.rms_delta2_z+=(dz-dz0)**2
    }
    d.pasos++;prev=cam;z=zh;dz0=dz
    if(guiada&&!w.follow){d.completa=w.info.startsWith('Fin');break}
    if(!guiada&&(hasta-(transversal?e:s))*sentido<=0){d.completa=true;break}
    stop=w.speed<.0001?stop+1:0
    if(stop>20)break
  }
  d.rms_delta_z=Math.sqrt(d.rms_delta_z/d.pasos)
  d.rms_delta2_z=Math.sqrt(d.rms_delta2_z/(d.pasos-1))
  for(const k of ['delta_z','delta2_z','delta_camara','rms_delta_z','rms_delta2_z'])d[k]=red(d[k])
  d.final=w.data.p.map(red)
  return d
}
const filas=[],tiempos=[]
const antes=performance.now()
for(const dir of [1,-1])for(const suave of [false,true]){
  for(const nombre of Object.keys(lineas))filas.push(test(nombre,dir,suave))
  for(const run of [false,true]){
    for(const e of [-1,-.50,0,.1,.25,.50,.75,1,1.15,1.35,1.60,1.85,2.10,2.20,2.40,2.65]){
      const t=performance.now(),k=test('paralela',dir,suave,e,run)
      tiempos.push((performance.now()-t)/k.pasos);filas.push(k)
    }
    for(const t of alto.modelo.centros_m)for(const ajuste of [-.08,0,.08]){
      const inicio=performance.now(),k=test('cruce',dir,suave,red(t+ajuste),run)
      tiempos.push((performance.now()-inicio)/k.pasos);filas.push(k)
    }
  }
}
const total=performance.now()-antes
function resumir(a){
  const suma=k=>a.reduce((r,x)=>r+x[k],0)
  const max=k=>Math.max(...a.map(v=>v[k]))
  return {n:a.length,pasos:suma('pasos'),sin_acabar:a.filter(u=>!u.completa).length,contactos:suma('contactos'),
      camara_baja:suma('camara_baja'),inversiones:suma('inversiones'),max_dz:max('delta_z'),max_delta2_z:max('delta2_z'),
      max_camara_m:max('delta_camara'),p95_rms_delta2_z:cuant(a.map(u=>u.rms_delta2_z),.95)}
}
const grupos=Object.fromEntries([...new Set(filas.map(v=>v.clase))].map(k=>[k,resumir(filas.filter(v=>v.clase===k))]))
const datos={grupos,total:resumir(filas),controles:{consultas,centros,error_centros_m:err,alturaMin,alturaMax},
  rendimiento:{total_ms:red(total),mediana_ms_paso_manual:red(cuant(tiempos,.5)),p95_ms_paso_manual:red(cuant(tiempos,.95))}}
writeFileSync(1,JSON.stringify({datos,filas}))
