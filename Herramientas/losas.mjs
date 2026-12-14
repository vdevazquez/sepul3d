import {superficieBarbacana,semillaBA} from '../PrototipoWeb/barbacana.js'
import banda from '../Arte/Calzada/Adoquin/Hiladas.json' with {type:'json'}
import {superficieLosa} from '../PrototipoWeb/losas.js'
import {superficiePlaza} from '../PrototipoWeb/adoquin.js'
import {composicion,semilla,periodo} from '../PrototipoWeb/mezcla.js'
import modulos from '../Arte/Plaza/Modulos.json' with {type:'json'}
import {deflateSync,crc32} from 'node:zlib'
import {writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const plaza=process.argv.includes('--plaza')
const lf=process.argv.includes('--los-fueros')
const asfalto=process.argv.includes('--calzada')
const piezas=process.argv.includes('--barbacana')
if([asfalto,plaza,lf,piezas].filter(Boolean).length>1)throw Error('Indica solo una opción de pavimento por llamada.')
const dir=piezas?'../Arte/Calzada/Adoquin/':asfalto?'../Arte/Calzada/':lf?'../Arte/Precision/Fueros/Tono/':plaza?'../Arte/Plaza/':'../Arte/Trigo/Firme/'
const {w,h,color,relieve,escala}=piezas?superficieBarbacana():asfalto?composicion('calzada'):lf?composicion():plaza?superficiePlaza():superficieLosa()
function u32(z){const b=Buffer.alloc(4);b.writeUInt32BE(z);return b}
function chunk(type,bytes){
 const body=Buffer.concat([Buffer.from(type),bytes])
 return Buffer.concat([u32(bytes.length),body,u32(crc32(body))])
}
function emitir(name,data,canales){
 const rgb=canales.length===3,n=canales.length
 const b=Buffer.alloc(h*(1+w*n))
 for(let i=0,k=0;i<h;i++){
  b[k++]=1
  for(let j=0;j<w;j++)for(const c of canales){
    const l=4*(i*w+j)+c;b[k++]=data[l]-(j?data[l-4]:0)
  }
 }
 const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([u32(w),u32(h),Buffer.from([8,rgb?2:0,0,0,0])])),
    ...(rgb?[chunk('sRGB',Buffer.from([0]))]:[chunk('gAMA',u32(100000))]),chunk('IDAT',deflateSync(b,{level:8})),chunk('IEND',Buffer.alloc(0))])
 writeFileSync(new URL(dir+name+'.png',import.meta.url),png)
 return createHash('sha256').update(png).digest('hex')
}
const ficha={w,h,ancho_m:16,fondo_m:8,altura_m:.006,lectura:'Color RGB8 sRGB. Altura y rugosidad de gris lineal. UV de Blender u=(s+1)/16 y v=1-(d+0,5)/8. La fila 0 del PNG corresponde a d=-0,5 m.',color:emitir('Color',color,[0,1,2]),altura:emitir('Altura',relieve,[0]),rugosidad:emitir('Rugosidad',relieve,[1])}
if(plaza){
 delete ficha.ancho_m;delete ficha.fondo_m
 ficha.altura_m=modulos.relieve_m
 ficha.lectura='Color RGB8 sRGB. Altura y rugosidad de gris lineal. UV de Blender = [U/ancho_m, 1-V/fondo_m]. Datos A,T,N en Modulos.json. U=(XY-A)·T, V=(XY-A)·N. Repetir ambas coordenadas.'
 for(const id of ['P01','P05'])ficha[id]={ancho_m:modulos.filas*modulos[id].ancho,fondo_m:modulos.columnas*modulos[id].fondo}
}
if(lf)Object.assign(ficha,{semilla,ancho_m:periodo,fondo_m:periodo,altura_m:escala,
 lectura:'LF02 · Color RGB8 sRGB. Altura y rugosidad de gris lineal. Repetir [x/1,82, y/1,82] en UV Blender. Fila 0 arriba. En UE V=1−y/1,82. El paño de suelo continúa por debajo. Mezclar con el terreno con la función de distancia cúbica suave respecto de LF02.borde_difuso, 0 a 0,55 m. Se omiten juntas y bordillos sin constatación. Tono visual estimado.'})
if(asfalto)Object.assign(ficha,{semilla,ancho_m:periodo,fondo_m:periodo,altura_m:escala,
 lectura:'BA01 · Color RGB8 sRGB. Altura y rugosidad de gris lineal. En Blender repetir x/1,82 e y/1,82. Fila 0 arriba. En UE V=1−y/1,82. Mezcla suave con el terreno entre 0 y 0,58 m del contorno BA01.borde_difuso. Sin juntas ni marcas inferidas. Grano y tono estimados.'})
if(piezas)Object.assign(ficha,banda,{semilla:semillaBA,ancho_m:banda.periodo,fondo_m:banda.periodo,altura_m:escala,repetir:true,
 lectura:'BA01 · Color RGB8 sRGB, altura y rugosidad de gris lineal. Con d hacia la izquierda y s sobre el eje suavizado, UV Blender [(s+origen_uv[0])/periodo, (−d+origen_uv[1])/periodo]. En UE invertir V. Repetir ambos. Misma transición de BA01 con el terreno en el borde de 0,58 m. Tamaño y color de estudio.'})
writeFileSync(new URL(dir+'Texturas.json',import.meta.url),JSON.stringify(ficha,null,2)+'\n')
console.log(ficha)
