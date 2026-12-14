import {banco,World,comienzo,objeto} from '../../Apoyo/Ramal/banco.mjs'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const archivo=k=>new URL(k,import.meta.url),leer=k=>fs.readFileSync(archivo(k),'utf8')
const firma=k=>createHash('sha256').update(fs.readFileSync(k)).digest('hex')
const f=leer('../medir.js'),raster=f.slice(f.indexOf(' const g=game'),f.indexOf(' let n=0,ultimo'))
const guion=new Function('return ('+leer('guion.js').replace('// RASTER',raster)+'\n)')()
const divisor=Number(process.env.DIVISOR||2),cada=Number(process.env.CADA||2),hasta=Number(process.env.HASTA||720)
const lectura=!!process.env.LEER
const d=archivo((process.env.SERIE||'Banco')+'/')
fs.mkdirSync(d,{recursive:true})
const resumen={motor:firma(process.env.MOTOR||archivo('AN5/motor.js.txt')),figuras:firma(process.env.FIGURAS||archivo('../AN2/figuras.js.txt')),
 medir:firma(archivo('../medir.js')),guion:firma(archivo('guion.js')),hz:60,divisor,cada,hasta,lectura,ensayos:[]}
const modos=(process.env.MODOS||'tercera,suave,primera,primeraSuave').split(',')
const casos=(process.env.CASOS||'espera,andar,correr,ramal').split(',')
for(const caso of casos)for(const modo of modos){
 const partida=comienzo();partida.lab=true
 const w=new World(partida),s=banco()
 assert(w.configure(false,true))
 if(lectura)for(let i=-1;i<36;i++){
  const grano=objeto('grano')
  s.nodes[i<0?'grano':'rastro'+i]=grano
  s.scene.add(grano)
 }
 globalThis.game={stage:s,w,opt:s.opt,tick:(dt,u)=>{w.step(dt,u);s.pisadas.avanzar(w)},draw:(dt,o)=>s.draw(w,dt,false,o)}
 const {medidas:r,evaluar}=guion({modo,caso,hasta,divisor,lectura})
 for(let i=0;i<=hasta;i+=cada)evaluar(i,lectura)
 const max=k=>Math.max(...r.muestras.map(x=>x[r.columnas.indexOf(k)]))
 const ocultos=r.muestras.filter(x=>!x[1]&&x[14]).length
 console.log(caso,modo,'oculta',ocultos,'cabeza',max('elviraCabeza'),'cuerpo',max('elvira'),'malla',max('mula'),'trigo',max('piso'),r.acciones.map(a=>a[2]))
 const ruta=new URL(caso+'_'+modo+'.json',d)
 fs.writeFileSync(ruta,JSON.stringify(r)+'\n')
 resumen.ensayos.push({caso,modo,n:r.muestras.length,ocultos,sha256:firma(ruta)})
 fs.writeFileSync(new URL('registro.json',d),JSON.stringify(resumen,null,2)+'\n')
}
