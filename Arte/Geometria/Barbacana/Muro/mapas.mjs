// Material de referencia lineal para Blender y Unreal. Sin dependencias externas.
import {crearMapas as primero} from './Continuidad/Inicial_paramento.js'
import {crearMapas,ancho,fondo,cota,relieve,semilla} from './paramento.js'
import {writeFileSync,readFileSync} from 'node:fs'
import {deflateSync,crc32} from 'node:zlib'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
function be(n){const b=Buffer.alloc(4); b.writeUInt32BE(n);return b}
function chunk(k,b){const p=Buffer.concat([Buffer.from(k),b]);return Buffer.concat([be(b.length),p,be(crc32(p))])}
const {width,height,color,altura}=crearMapas()
const base=primero()
if(base.width!==1536||base.height!==768||width!==2048||height!==1024)throw Error('Dimensiones inesperadas')
for(let y=0;y<base.height;y++)for(let x=0;x<base.width*4;x++){
 const k=y*width*4+x,j=y*base.width*4+x
 if(color[k]!==base.color[j]||altura[k]!==base.altura[j])throw Error('Diferencia en original '+[x,y,j,k])
}
function img(d,c){
 const header=Buffer.concat([be(width),be(height),Buffer.from([8,c===3?2:0,0,0,0])])
 const data=Buffer.alloc((width*c+1)*height)
 let t=0
 for(let j=height-1;j>=0;j--){
  t++
  for(let i=0;i<width;i++)for(let a=0;a<c;a++)data[t++]=d[4*(j*width+i)+a]
 }
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',deflateSync(data)),chunk('IEND',Buffer.alloc(0))])
}
function hash(d){return createHash('sha256').update(d).digest('hex')}
const salida={control:{filas:768,columnas:1536,canales_rgba:8,diferencias:0},tamano_px:[width,height],ancho_m:ancho,fondo_m:fondo,cota_inferior_m:cota,semilla,relieve_m:relieve,
 coeficiente_color_sRGB:'b4ad9f',UV:'u=(XY-O)·T/(88/3), v=(z-75,5)/(44/3) en Blender y DataTexture sin flipY. v invertida en glTF y Unreal. Repetición en la cara de retorno y tapas horizontales.',
 color:'RGB lineal de 8 bits, multiplicar por el coeficiente convertido a lineal. Altura para sombreado sin desplazamiento.',
 fuente:'Interpretación propia. Observación exterior del paseo del 26/09/2026 según El Pregonero y El Adelantado. Sin píxeles de las fuentes. Límites litológicos, despiece y color sin medir.',
 sha256:{},sin_compresion_RGBA8_desde_abajo:{Color:hash(color),Altura:hash(altura)}}
for(const [k,d,c]of[['Color',color,3],['Altura',altura,1]])writeFileSync(k+'.png',img(d,c))
for(const k of ['Color.png','Altura.png','paramento.js','Perfil.json'])salida.sha256[k]=hash(readFileSync(k))
writeFileSync('Mapas.json',JSON.stringify(salida,null,2)+'\n')
console.log(salida)
