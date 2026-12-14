import {guardar,verificar,leer,sha,prueba,web,fuentes,ampliar,func,guion,clasica,maniobra,modo,tics,divisor,dest} from './base.mjs'
import {writeFileSync,mkdirSync}from'node:fs'
import assert from'node:assert/strict'
import {pruebas}from'./contactos.mjs'
import {gestos}from'./gestos.mjs'
const {T,World,main,banco,persona,spawn}=await import(prueba('Figuras/Apoyo/Ramal/banco.mjs'))
const {huellaSombra}=await import(web('sombraContacto'))
const origen={fuentes,modo,clasica,divisor,fisica:60,dibujo:60/tics,nodo:process.version,three:T.REVISION}
const st=banco(modo.includes('suave')),w=new World(spawn())
for(let j=0;j<2;j++){
 const v=persona(j?'vecina':'vecino')
 st.nodes['paso'+j]=v
 st.scene.add(v)
}
Object.assign(st.opt,{eye:modo.startsWith('primera'),cars:false,trees:true})
st.resize=()=>{}
st.shadows.mula=huellaSombra(st.nodes.mula,1.7,1.7*1.65)
const detalle=!process.env.SINCONTACTO
const choque=detalle?pruebas(st,w):null
const postura=gestos(st,w)
const tick=(dt,input)=>{
 w.step(dt,input)
 const pasos=st.pisadas.avanzar(w)
 choque?.actitud(pasos)
}
function draw(dt,previa){st.draw(w,dt,false,previa)}
function applyLayers(){assert(w.configure(false,true))}
globalThis.window=globalThis
globalThis.game={w,main,stage:st,opt:st.opt,applyLayers,tick,draw}
applyLayers()
draw(1/60,false)
if(!clasica)func(leer(maniobra))()
func(leer(guion))({kind:'ruta'})
window.contactos=n=>{
 choque?.cuadro()
 postura.cuadro()
}
func(ampliar())({divisor})
let fin=false
const cuadros=[]
while(!fin&&cuadros.length<Number(process.env.HASTA||7800)){
 const b=window.controlContinuidad()
 cuadros.push(...b.filas);fin=b.fin
 if(process.env.PROGRESO&&cuadros.length%600===0)console.log(cuadros.length)
}
const visitas=[]
for(const fila of cuadros){
 const q=Object.fromEntries(window.campos.map((k,j)=>[k,fila[j]]))
 visitas.push(q)
}
const resumen={...origen,n:cuadros.length,fin,tics:window.i,acciones:window.record,
 cruces:window.controlesCruce,vistas:{},visibilidad:[],contacto:choque?.cerrar(),gestos:postura.cerrar()}
const picos=(lista,campos)=>{
 const r={}
 for(const k of campos)for(const q of lista){
  if(!r[k]||r[k].x<q[k])r[k]={x:q[k],n:q.n,t:tics*q.n/60,porcentaje:q.potencial}
 }
 return r
}
const periodos=(lista,k)=>{
 const r=[]
 for(const q of lista){
  if(!q[k])continue
  if(!r.length||r.at(-1)[1]+1<q.n)r.push([q.n,q.n])
  else r.at(-1)[1]=q.n
 }
 return r
}
for(const [i,q]of visitas.entries()){
 const p=visitas[i-1]
 if(!p||p.visible!==q.visible)resumen.visibilidad.push([p,q])
 q.efectiva=q.visible?q.potencial:0
 q.tapada0=q.potencial?100*q.paso0Mula/q.potencial:0
 q.tapada1=q.potencial?100*q.paso1Mula/q.potencial:0
 q.delta=p?Math.abs(p.efectiva-q.efectiva):0
 q.expuesta=q.visible?Math.max(0,q.potencial-q.paso0Mula-q.paso1Mula):0
}
for(const [titulo,a,b]of [['inicio',0,149],['camino',150,1169],['mirada',1170,1660],['acercar',1661,2100],
 ['viajero1',2101,2699],['viajero2',2700,3059],['vuelta',3060,3239],['soltar',3240,3361],['despedida',3362,9000]]){
 const lista=visitas.filter(q=>q.n*tics>=a&&q.n*tics<=b)
 if(!lista.length)continue
 const visible=lista.filter(q=>q.visible)
 const bajar=k=>lista.reduce((prev,q)=>prev[k]<q[k]?prev:q)
 const mano=bajar('distanciaCabeza')
 resumen.vistas[titulo]={a,b,n:lista.length,oculta:lista.length-visible.length,fuera:visible.filter(q=>!q.potencial).length,
  huecoMinimo:mano.distanciaCabeza,en:mano.n,
  maximos:picos(lista,['saltoCamara','potencial','carga','testera','contraRostro','contraElvira','paso0Mula','paso1Mula',
  'tapada0','tapada1','paso0Cara','paso1Cara','delta','expuesta']),
  rostro:periodos(visible,'contraRostro'),cuerpo:periodos(visible,'contraElvira')}
}
if(fin){
 assert.equal(window.record.length,clasica?3:5)
 assert(window.record.slice(0,-1).every(q=>q[1]===true))
 assert(window.record.at(-1)[1]>186)
}
verificar()
guardar(modo+'.json',resumen)
writeFileSync(new URL(modo+'-filas.json',dest),JSON.stringify({columnas:window.campos,cuadros})+'\n')
console.log(modo,cuadros.length,window.i,window.record,window.controlesCruce)
console.log('ocultaciones',resumen.visibilidad.map(([p,q])=>[q.n,q.visible,p?.potencial,q.potencial]))
if(detalle)console.log('alertas',Object.keys(resumen.contacto.incidencias),Object.keys(resumen.contacto.choques))
console.log('cambios',resumen.gestos.cambios.map(q=>[q.t,q.manoLocal,q.anillaLocal,q.hausdorff]))
