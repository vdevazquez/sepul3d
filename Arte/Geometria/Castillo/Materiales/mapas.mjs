// Genera el acabado desde lecturas métricas y ruido periódico. No lee fotos.
// Ejecutar con Node 24, sin dependencias externas.
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {deflateSync,crc32} from 'node:zlib'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
import {piezas,crearMapas} from './fabrica.js'
const destino=resolve(process.argv[2]||'.')
const dir=process.argv[3]||'ambos'
const resolucion=Number(process.argv[4]||1024)
function be(n){const b=Buffer.alloc(4);b.writeUInt32BE(n);return b}
function chunk(k,b){const p=Buffer.concat([Buffer.from(k),b]);return Buffer.concat([be(b.length),p,be(crc32(p))])}
function png(d,pixels,canales){
 const [w,h]=d.tamano_px
 const header=Buffer.concat([be(w),be(h),Buffer.from([8,canales===3?2:0,0,0,0])])
 const b=Buffer.alloc((w*canales+1)*h)
 for(let i=0;i<h;i++)b.set(pixels.subarray(i*w*canales,(i+1)*w*canales),i*(w*canales+1)+1)
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',deflateSync(b)),chunk('IEND',Buffer.alloc(0))])
}
for(const d of piezas){
 if(dir!=='ambos'&&dir!==d.directorio)continue
 if(d.directorio==='Regidor')d.tamano_px=[resolucion,resolucion]
 const {color:c,altura:a}=crearMapas(d)
 const folder=resolve(destino,d.directorio)
 mkdirSync(folder,{recursive:true})
 const info={...d,color:'RGB8 lineal. Multiplicar por COLOR_0, que ya incorpora coeficiente_color_sRGB convertido a lineal. Altura L8 para iluminación, sin desplazar geometría ni cambiar colisión.',
   fuente:'Estudio procedural propio. Contraste con dos originales de Jl FilpoC del 18/02/2025, CC BY-SA 4.0. No se transfieren píxeles. La lectura de juntas es parcial y el relieve es una hipótesis.',
   sha256:{},texeles_desde_arriba:{Color_RGB8:sha(c),Altura_L8:sha(a)},entradas:{}}
 for(const [nombre,img,nc] of [['Color.png',c,3],['Altura.png',a,1]]){
  const b=png(d,img,nc)
  info.sha256[nombre]=sha(b)
  writeFileSync(resolve(folder,nombre),b)
 }
 for(const k of ['mapas.mjs','fabrica.js','Hiladas.json','Observacion.json'])info.entradas[k]=sha(readFileSync(k))
 writeFileSync(resolve(folder,'Mapas.json'),JSON.stringify(info,null,2)+'\n')
 console.log(d.nombre,d.tamano_px,info.sha256)
}
