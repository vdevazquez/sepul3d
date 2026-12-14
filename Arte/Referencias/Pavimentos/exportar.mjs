// Salidas para Blender y Unreal del mismo cálculo usado por el prototipo. Node 22.12 o posterior.
import {mkdirSync,writeFileSync} from 'node:fs'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import {deflateSync,crc32} from 'node:zlib'
import {createHash} from 'node:crypto'
import {matrizCarcel,superficieCarcel} from './carcel.js'
import mod from './Modulo.json' with {type:'json'}
const ruta=resolve(process.argv[2]||dirname(fileURLToPath(import.meta.url)))
const hash=x=>createHash('sha256').update(x).digest('hex')
function u32(z){const b=Buffer.alloc(4);b.writeUInt32BE(z);return b}
function chunk(type,bytes){
 const body=Buffer.concat([Buffer.from(type),bytes])
 return Buffer.concat([u32(bytes.length),body,u32(crc32(body))])
}
function emitir(dir,w,h,name,data,canales){
 const rgb=canales.length===3,n=canales.length
 const b=Buffer.alloc(h*(1+w*n))
 for(let i=0,k=0;i<h;i++){
  b[k++]=1
  for(let j=0;j<w;j++)for(const c of canales){
   const l=4*(i*w+j)+c
   b[k++]=data[l]-(j?data[l-4]:0)
  }
 }
 const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([u32(w),u32(h),Buffer.from([8,rgb?2:0,0,0,0])])),
    ...(rgb?[chunk('sRGB',Buffer.from([0]))]:[chunk('gAMA',u32(100000))]),
    chunk('IDAT',deflateSync(b,{level:8})),chunk('IEND',Buffer.alloc(0))])
 writeFileSync(resolve(dir,name+'.png'),png)
 return hash(png)
}
for(const ancho of [1024,2048]){
 const {w,h,color,relieve,escala}=superficieCarcel(ancho)
 const dir=resolve(ruta,w===2048?'.':'Ligero')
 mkdirSync(dir,{recursive:true})
 const ficha={
  w,h,ancho_m:mod.ancho_m,fondo_m:mod.fondo_m,altura_m:escala,uv_blender_desde_abajo:matrizCarcel,
  lectura:'T02 · Una sola isla UV para el contorno de la Cárcel. Color RGB8 sRGB. Altura y rugosidad de gris lineal. Multiplicar la matriz de Blender por (E,N,1) local. En glTF y UE usar v=1−v_Blender. Extender los bordes, sin repetición. Relieve visual sin desplazamiento físico.',
  semilla:mod.semilla,
  color:emitir(dir,w,h,'Color',color,[0,1,2]),
  altura:emitir(dir,w,h,'Altura',relieve,[0]),
  rugosidad:emitir(dir,w,h,'Rugosidad',relieve,[1]),
  web_rgba8:{color:hash(color),relieve:hash(relieve)}
 }
 writeFileSync(resolve(dir,'Texturas.json'),JSON.stringify(ficha,null,2)+'\n')
 console.log(w,h,ficha.web_rgba8)
}
