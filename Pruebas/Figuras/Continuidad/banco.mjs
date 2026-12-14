/**
 * Ensayo previo con el mismo guion y los métodos originales de World,
 * Stage.draw y pisadas. Permite inyectar un motor candidato por la variable
 * MOTOR sin instalarlo en el juego. No genera imágenes ni mide rendimiento.
 */
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {World,main,spawn,banco,T} from '../Apoyo/Ramal/banco.mjs'
import {huellaSombra} from '../../../PrototipoWeb/sombraContacto.js'
const aqui=new URL('./',import.meta.url),file=s=>new URL(s,aqui)
const sello=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const funcion=f=>new Function('return ('+fs.readFileSync(f,'utf8')+'\n)')()
const motor=process.env.MOTOR||file('../../../PrototipoWeb/motor.js')
const carpeta=fileURLToPath(file((process.env.SERIE||'Banco')+'/'))
const toma=file('../../reproducir.js'),medir=file('medir.js')
const ejecutar=funcion(toma),evaluar=funcion(medir)
const divisor=Number(process.env.DIVISOR||2)
const continua=process.env.CONTINUA==='1'
const registro={continua,motor:sello(motor),guion:sello(toma),medir:sello(medir),node:process.version,three:T.REVISION,
 resolucion:[1280,720],motor_hz:60,toma_hz:30,subdivisor:divisor,modos:{}}
fs.mkdirSync(carpeta,{recursive:true})
globalThis.window=globalThis
let anterior=null
for(const nombre of (process.env.MODOS||'tercera,suave,primera').split(',')){
 const st=continua&&anterior?anterior:banco(nombre.includes('suave')),w=new World(spawn())
 if(continua&&anterior)st.pisadas.soltar()
 anterior=st;st.opt.gentle=nombre.includes('suave')
 st.opt.eye=nombre.startsWith('primera');st.opt.cars=false;st.opt.trees=true
 st.resize=()=>{}
 st.shadows.mula=huellaSombra(st.nodes.mula,1.7,1.7*1.65)
 const aplicar=()=>{if(!w.configure(false,true))throw Error('Árbol en el inicio')}
 globalThis.game={w,main,stage:st,opt:st.opt,applyLayers:aplicar,tick:(dt,u)=>{w.step(dt,u);st.pisadas.avanzar(w)},
  draw:(dt,preparada)=>st.draw(w,dt,false,preparada)}
 aplicar();if(!continua||!process.env.SINREINICIO||nombre==='tercera')game.draw(1/60,false)
 ejecutar({kind:'ruta'});evaluar({divisor})
 const medidas=[]
 let fin=false
 while(!fin&&medidas.length<Number(process.env.HASTA||5600)){
  const bloque=window.controlContinuidad()
  medidas.push(...bloque.filas)
  fin=bloque.fin
 }
 const campos=window.campos,objetos=medidas.map(f=>Object.fromEntries(f.map((v,j)=>[campos[j],v])))
 const cambios=[]
 for(const [i,p] of objetos.entries())if(i&&p.visible!==objetos[i-1].visible)cambios.push([objetos[i-1],p])
 const datos={acciones:window.record,tics:window.i,estado:w.info,n:medidas.length,saltos:cambios}
 registro.modos[nombre]=datos
 fs.writeFileSync(carpeta+nombre+'.json',JSON.stringify({columnas:campos,cuadros:medidas})+'\n')
 fs.writeFileSync(carpeta+'registro.json',JSON.stringify(registro,null,2)+'\n')
 console.log(nombre,medidas.length,cambios.map(([a,b])=>[a.n,b.visible,a.potencial,b.potencial]),w.info)
}
