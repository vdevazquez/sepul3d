import fs from 'node:fs'
import {World,main,spawn,banco,T} from '../Apoyo/Ramal/banco.mjs'
import {huellaSombra} from '../../../PrototipoWeb/sombraContacto.js'
const archivo=s=>new URL(s,import.meta.url)
const funcion=f=>new Function('return ('+fs.readFileSync(f,'utf8').replace('k<120&&!fin','k<26&&!fin')+'\n)')()
const ejecutar=funcion(archivo('../../reproducir.js')),evaluar=funcion(archivo('medir.js'))
globalThis.window=globalThis
const divisor=Number(process.env.DIVISOR||4)
const st=banco(false)
st.opt.eye=false;st.opt.cars=false;st.opt.trees=true
st.resize=()=>{}
st.shadows.mula=huellaSombra(st.nodes.mula,1.7,1.7*1.65)
const objetivo=[]
function probar(a,s,w,k,suave){
 st.opt.gentle=suave
 globalThis.ajuste={a,s,w,k}
 const mundo=new World(spawn())
 const aplicar=()=>{if(!mundo.configure(false,true))throw Error('Árbol en el inicio')}
 globalThis.game={w:mundo,main,stage:st,opt:st.opt,applyLayers:aplicar,tick:(dt,u)=>{mundo.step(dt,u);st.pisadas.avanzar(mundo)},
  draw:(dt,preparada)=>st.draw(mundo,dt,false,preparada)}
 st.pisadas.soltar();aplicar();game.draw(1/60,false)
 ejecutar({kind:'ruta'});evaluar({divisor})
 const datos=window.controlContinuidad().filas
 const maximo=f=>Math.max(...datos.map(f))
 const pico=j=>maximo(h=>h[j]||0)
 const r={a,s,w,k,suave,
  cara:pico(13),cuerpo:pico(14),salto:pico(9),
  delta:maximo((h,i)=>i?Math.abs(h[10]-datos[i-1][10]):0),
  pico:pico(10),oculta:datos.filter(h=>!h[1]).length,
  camLead:mundo.camLead,side:mundo.side}
 objetivo.push(r)
 console.log([a,s,w,k,Number(suave),r.cara,r.cuerpo,r.salto,r.delta,r.pico,r.oculta].map(v=>+v.toFixed(5)).join(' '))
}
const pruebas=JSON.parse(process.env.PRUEBAS||'{}')
for(const a of pruebas.a||[.78,.924,1])for(const s of pruebas.s||[.72,.98,1.23])for(const w of pruebas.w||[.75,1,1.29])for(const k of pruebas.k||[6])for(const suave of pruebas.g||[false])probar(a,s,w,k,suave)
