// Recrea las pruebas de la subida y la marcha asistida al Conde con cámara normal y suavizada.
// Para el enlace, arranca a 40 cm del Trigo o desde el punto de ensayo frente al Teatro.
// Salida para Blender en memoria. No modifica la partida ni el proyecto web.
import {spawn,World,bearing,C} from '../../PrototipoWeb/motor.js'
import {hill,arranqueSubida,access,height,wall} from '../../PrototipoWeb/geo.js'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {relative} from 'node:path'
import {fileURLToPath} from 'node:url'
const base=new URL('../../PrototipoWeb/',import.meta.url)
const sha={}
function registrar(url){
 const f=relative(fileURLToPath(base),fileURLToPath(url)).replaceAll('\\','/')
 if(f in sha)return
 const data=readFileSync(url)
 sha[f]=createHash('sha256').update(data).digest('hex')
 if(!f.endsWith('.js'))return
 for(const item of data.toString('utf8').matchAll(/^import\s+.+?\s+from\s+['"](\.[^'"]+)['"]/gm))registrar(new URL(item[1],url))
}
registrar(new URL('motor.js',base))
// La interfaz no participa en el cronómetro. Conservamos su versión para cotejar los arranques.
const sha_interfaz=createHash('sha256').update(readFileSync(new URL('juego.js',base))).digest('hex')
const guia=process.argv.includes('--enlace')?access:hill
const out={eje:guia===hill?'Subida El Salvador':'Los Fueros · Conde · Teatro',node:process.version,sha,sha_interfaz,hz:C.simulacionHz,radio:C.radioElvira,eye:C.ojo,longitud:guia.length,capas:{coches:false,arboles:true,arquitectura:true},rutas:{}}
const dt=1/C.simulacionHz
for(const dir of [1,-1])for(const gentle of [false,true]){
 const d=spawn()
 d.lab=true;d.entry=-1;d.p=guia===hill?(dir===1?arranqueSubida.slice():guia.at(guia.length-.3)):(dir===1?guia.at(.4):arranqueSubida.slice())
 d.a=d.yaw=guia===hill&&dir===1?-1.145:bearing(d.p,guia.at(dir===1?2:guia.length-2))
 const w=new World(d),ra=dir===1?'subida':'bajada',name=ra+(gentle?'_suave':'_normal')
 if(!w.configure(out.capas.coches,out.capas.arboles))throw Error('La configuración de capas de prueba no es válida.')
 w.startWalk(guia,dir)
 const rows=[],start=performance.now()
 let prev=null,hombro=0,salto=0,pkSalto=0,arm=Infinity,vel=0,avatar=0,cam=0,solapeXY={},reach=0
 for(let k=0;k<11000;k++){
  w.step(dt,{})
  const obj=w.camera(dt,false,gentle),r=guia.near(d.p),gp=height(d.p)
  if(wall(d.p,C.radioElvira-.0005,true))avatar++
  const plan=wall(obj.position,.12,true)
  if(plan)solapeXY[plan.id]=(solapeXY[plan.id]||0)+1
  if(wall(obj.position,.12,true,obj.z))cam++
  arm=Math.min(arm,obj.arm);vel=Math.max(vel,w.speed);reach=Math.max(reach,r.d)
  if(obj.shoulder)hombro++
  if(prev){
    const cambio=Math.hypot(prev.position[0]-obj.position[0],prev.position[1]-obj.position[1],prev.z-obj.z)
    if(cambio>salto){salto=cambio;pkSalto=r.m}
  }
  prev=obj
  rows.push([r.m,...d.p,gp,...obj.position,obj.z,obj.yaw,obj.pitch].map(q=>+q.toFixed(5)))
  if(!w.follow)break
 }
 const elapsed=performance.now()-start
 if(w.follow||!w.info.startsWith('Fin'))console.error(name+' sin completar',rows.at(-1),w.info)
 out.rutas[name]={frames:rows.length,duracion_s:rows.length*dt,pk_inicio_m:rows[0][0],pk_fin_m:rows.at(-1)[0],tiempo_cpu_con_registro_ms_paso:elapsed/rows.length,desvio_max_m:reach,velocidad_max_m_s:vel,brazo_min_m:arm,hombro,cambio_max_camara_m:salto,cambio_max_pk_m:pkSalto,toques_avatar:avatar,toques_camara_con_cota:cam,solape_camara_en_planta:solapeXY,resultado:w.info,rows}
}
process.stdout.write(JSON.stringify(out))
