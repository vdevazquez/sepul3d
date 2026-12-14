// Control independiente del modo de comparación con MDT05, sin inyectar geometría.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import info from '../medicion_desembarco.json' with {type:'json'}
import perfil from './Perfil_2.json' with {type:'json'}
globalThis.location={search:'?mdt05=1'}
const {World,spawn,C,bearing}=await import('../../../PrototipoWeb/motor.js')
const {height,original,wall,onStairs,usarNube}=await import('../../../PrototipoWeb/geo.js')
const {bordeCells,bordeZ}=await import('../../../PrototipoWeb/borde.js')
assert(!usarNube)
assert.equal(bordeCells.size,0)
for(const [x,y] of perfil.vertices){
    assert.equal(bordeZ(x,y),undefined)
    assert.equal(height([x,y]),original([x,y]))
}
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=info
const pos=(s,m)=>o.map((q,i)=>q+(s-L)*u[i]+m*v[i])
const pk=p=>L+p.reduce((t,y,i)=>t+(y-o[i])*u[i],0)
const filas=[]
for(const dir of [1,-1])for(const e of [1.15,1.40,1.85]){
  const d=spawn()
  d.lab=true;d.entry=-1
  d.p=pos(dir>0?75.20:90.15,e)
  d.a=d.yaw=bearing(d.p,pos(82.,e))
  const w=new World(d)
  assert(w.configure(false,true));w.updateNPCs()
  let n=0
  for(let i=0;i<1200;i++){
    w.step(1/C.simulacionHz,{y:1,run:true})
    const p=w.data.p,s=pk(p)
    if(s>=77.5&&s<=87.85){
      assert(!onStairs(p))
      assert(Math.abs(w.speed-C.correr)<1.e-5,JSON.stringify({speed:w.speed,s,e,dir}))
      assert(!wall(p,C.radioElvira-.0005,true))
      n++
    }
    if(dir>0?s>87.85:s<77.50)break
  }
  assert(n>=145&&n<=150)
  filas.push({dir,E_m:e,pasos_sin_limite:n,velocidad_m_s:C.correr})
}
const archivo=f=>new URL(f,import.meta.url)
const hash=f=>createHash('sha256').update(readFileSync(archivo(f))).digest('hex')
const datos={node:process.version,borde_sha256:hash('../../../PrototipoWeb/borde.js'),motor_sha256:hash('../../../PrototipoWeb/motor.js'),
  metodo:'Simulación con la opción mdt05=1, sin cambiar el código del motor. El límite y la superficie de 2025 permanecen inactivos.',
  n_alturas_identicas_MDT05:perfil.vertices.length,celdas_activas:bordeCells.size,pruebas:filas}
console.log(datos)
if(process.argv.includes('--guardar'))writeFileSync(archivo('./Control_MDT05.json'),JSON.stringify(datos,null,1)+'\n')
