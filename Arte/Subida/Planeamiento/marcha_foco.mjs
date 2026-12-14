// Ensayo de entrada a velocidad de carrera, pasando por la franja en ambos sentidos.
// El ajuste temporal de velocidad afecta solo al jugador libre, sin alterar vías, animales ni obstáculos.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import info from '../medicion_desembarco.json' with {type:'json'}
import perfil from './Perfil_2.json' with {type:'json'}
import suave from './Perfil_2_suave.json' with {type:'json'}
import {limitarCarrera} from './limite_experimental.mjs'
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const WEB='../../../PrototipoWeb/',borde=WEB+'borde.js',geo=WEB+'geo.js',motor=WEB+'motor.js'
const fuentes=['./Perfil_2.json','./Perfil_2_suave.json','./limite_experimental.mjs','../medicion_desembarco.json',
  '../../Nube/suelo2025.json',borde,geo,motor,WEB+'contornos.json',WEB+'control.json']
const sha=Object.fromEntries(fuentes.map(f=>[f,hash(f)]))
const casos={actual:null,dos:perfil,regularizado:suave,moderado:perfil}
const modo=process.argv[2]
const integrado=modo==='nativo'
if(!integrado&&file(borde).toString().includes('Perfil_2.json')){
  throw new Error('El perfil ya pertenece a la malla activa. Para repetir la comprobación ejecuta node verificar_nativo.mjs.')
}
const red=x=>+x.toFixed(7)
if(!integrado&&!Object.hasOwn(casos,modo)){
  const resultados={},listas={}
  for(const k of Object.keys(casos)){
    const run=spawnSync(process.execPath,[fileURLToPath(import.meta.url),k],{encoding:'utf8',maxBuffer:24*1024*1024})
    assert.equal(run.status,0,run.stderr)
    const {datos,filas}=JSON.parse(run.stdout)
    resultados[k]=datos
    listas[k]=filas
    console.log(k,JSON.stringify(datos.grupos))
  }
  for(const [i,t] of listas.dos.entries())if(!t.carrera||t.valor<1.12||t.valor>=2.2||t.clase==='cruce')assert.deepEqual(t,listas.moderado[i])
  for(const k in listas)assert.equal(resultados[k].total.sin_acabar,0)
  for(const f of fuentes)assert.equal(hash(f),sha[f])
  writeFileSync(url('./Detalle_carrera.json.gz'),gzipSync(JSON.stringify(listas),{level:9}))
  writeFileSync(url('./Prueba_carrera.json'),JSON.stringify({
    node:process.version,fecha:'2026-12-14',sha256:sha,
    metodo:'Comienzo desde reposo antes de la franja. Se registran solo pasos sobre S 77,50–87,85, con cámara en primera y tercera persona. Las entradas a mano prueban andar, carrera solicitada y giro transversal. Se mantienen los controles del ramal, animales y paredes.',
    modos:{actual:'malla integrada',dos:'dos divisiones y sigma 0,11 m',regularizado:'dos divisiones y sigma 0,18 m',moderado:'perfil dos y limitación local de carrera por dirección manual sin ramal'},
    igualdad_fuera_del_limite:true,archivo:'Detalle_carrera.json.gz',sha256_detalle:hash('./Detalle_carrera.json.gz'),resultados},null,1)+'\n')
  process.exit()
}
const patch=casos[modo]
if(!integrado)globalThis.limitarCarreraSubida=limitarCarrera
let hook
if(patch){
  hook=registerHooks({load(path,context,next){
    const res=next(path,context)
    if(path===url(borde).href){
      const src=Buffer.from(res.source).toString('utf8')
      const key=/const piezas=(\[[^\n]*?\])\n/
      assert(key.test(src))
      return {...res,source:src.replace(key,(_,all)=>'const piezas='+all+'.concat(['+JSON.stringify(patch)+'])\n')}
    }
    if(path===url(motor).href&&modo==='moderado'){
      const src=Buffer.from(res.source).toString('utf8')
      const key='const desired=offset(d.p,dir,targetSpeed)'
      const ptr=src.includes(key)?key:'const desired=offset([0,0],dir,targetSpeed)'
      assert(src.includes(ptr))
      const cambio='if(!stairs&&!f&&!s.ramal&&input.run)targetSpeed=globalThis.limitarCarreraSubida(d.p,dir,targetSpeed,C)\n  '
      return {...res,source:src.replace(ptr,cambio+ptr)}
    }
    return res
  }})
}
const {World,spawn,C,bearing}=await import(motor)
const {height,wall,dist}=await import(geo)
if(hook)hook.deregister()
const dt=1/C.simulacionHz
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=info
const pos=(s,m)=>o.map((q,i)=>q+(s-L)*u[i]+m*v[i])
const pk=p=>L+p.reduce((t,y,i)=>t+(y-o[i])*u[i],0)
const lado=p=>p.reduce((t,y,i)=>t+(y-o[i])*v[i],0)
function nuevo(p,q){
  const st=spawn()
  st.lab=true;st.entry=-1;st.p=p;st.yaw=st.a=bearing(p,q)
  const w=new World(st)
  assert(w.configure(false,true));w.updateNPCs()
  return w
}
function test(clase,sentido,primera,valor,carrera){
  const transversal=clase==='cruce'
  const [x,y]=transversal?[-.50,2.50]:[75.85,89.30]
  const desde=sentido===1?x:y,hasta=sentido===1?y:x
  const w=transversal?nuevo(pos(valor,desde),pos(valor,hasta)):nuevo(pos(desde,valor),pos(hasta,valor))
  const d={clase,sentido,primera,valor,carrera,completa:false,pasos:0,contactos:0,camara_baja:0,inversiones:0,
    max_dz:0,max_delta2_z:0,max_delta_camara:0,rms_delta2_z:0,pk_mayor_dz:null,velocidad_en_max:null}
  let z=height(w.data.p),prev=null,dz0=null,stop=0
  for(let j=0;j<3500;j++){
    w.step(dt,{y:1,run:carrera})
    const p=w.data.p,cam=w.camera(dt,primera,false),zh=height(p),s=pk(p),e=lado(p)
    const dz=zh-z
    if(s>=77.50&&s<=87.85){
      if(wall(p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z))d.contactos++
      if(cam.z<height(cam.position)+.12)d.camara_baja++
      if(!transversal&&dz*sentido<-.00001)d.inversiones++
      if(Math.abs(dz)>d.max_dz){d.max_dz=Math.abs(dz);d.pk_mayor_dz=red(s);d.velocidad_en_max=red(w.speed)}
      if(prev){
        const dc=Math.hypot(dist(prev.position,cam.position),cam.z-prev.z)
        d.max_delta_camara=Math.max(d.max_delta_camara,dc)
        d.max_delta2_z=Math.max(d.max_delta2_z,Math.abs(dz-dz0))
        d.rms_delta2_z+=(dz-dz0)**2
      }
      d.pasos++
    }
    prev=cam;z=zh;dz0=dz
    if((hasta-(transversal?e:s))*sentido<=0){d.completa=true;break}
    stop=w.speed<.0001?stop+1:0
    if(stop>20)break
  }
  d.rms_delta2_z=Math.sqrt(d.rms_delta2_z/Math.max(1,d.pasos-1))
  for(const k of ['max_dz','max_delta2_z','max_delta_camara','rms_delta2_z'])d[k]=red(d[k])
  return d
}
const filas=[]
for(const dir of [1,-1])for(const primera of [false,true]){
  for(const e of [0,1.10,1.121,1.15,1.25,1.40,1.60,1.75,1.85,1.95,2,2.05,2.10,2.15,2.20,2.4]){
    filas.push(test('carrera',dir,primera,e,true))
  }
  for(const e of [1.15,1.40,1.85,2])filas.push(test('pie',dir,primera,e,false))
  for(const t of [78.55,80.55,82.55,84.50,86.60])filas.push(test('cruce',dir,primera,t,true))
}
function resumir(a){
  const suma=k=>a.reduce((r,x)=>r+x[k],0)
  const max=k=>Math.max(...a.map(v=>v[k]))
  return {n:a.length,pasos:suma('pasos'),sin_acabar:a.filter(u=>!u.completa).length,contactos:suma('contactos'),
      camara_baja:suma('camara_baja'),inversiones:suma('inversiones'),max_dz:max('max_dz'),max_delta2_z:max('max_delta2_z'),
      max_camara_m:max('max_delta_camara'),rms_delta2_z_max:max('rms_delta2_z')}
}
const grupos=Object.fromEntries(['carrera','pie','cruce'].map(k=>[k,resumir(filas.filter(v=>v.clase===k))]))
const datos={grupos,total:resumir(filas)}
writeFileSync(1,JSON.stringify({datos,filas}))
