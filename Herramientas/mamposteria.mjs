// Exportación sin dependencias externas. PNG RGB lineal sin curva sRGB ni corrección de gamma.
import {caliza} from '../PrototipoWeb/caliza.js'
import {deflateSync,crc32} from 'node:zlib'
import {mkdirSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
const out=resolve(process.argv[2]||fileURLToPath(new URL('../Arte/Luz/Caliza/',import.meta.url)))
mkdirSync(out,{recursive:true})
const {n,color,relieve,periodo,escalaRelieve}=caliza()
function u32(z){const b=Buffer.alloc(4);b.writeUInt32BE(z);return b}
function chunk(type,bytes){
 const body=Buffer.concat([Buffer.from(type),bytes])
 return Buffer.concat([u32(bytes.length),body,u32(crc32(body))])
}
function generar(name,data){
 const b=Buffer.alloc(n*(1+n*3))
 for(let i=0,o=0;i<n;i++){
  b[o++]=0
  for(let j=0;j<n;j++){const h=4*(i*n+j);b[o++]=data[h];b[o++]=data[h+1];b[o++]=data[h+2]}
 }
 const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([u32(n),u32(n),Buffer.from([8,2,0,0,0])])),chunk('IDAT',deflateSync(b,{level:9})),chunk('IEND',Buffer.alloc(0))])
 writeFileSync(resolve(out,name),png)
 return createHash('sha256').update(png).digest('hex')
}
const informe={n,periodo_m:periodo,relieve_m:escalaRelieve,codificacion:'RGB8 lineal. Repetir UV glTF / 3. Multiplicar color por COLOR_0. Usar altura como relieve, sin desplazar geometría ni cambiar colisión.',color:generar('Caliza_Color.png',color),altura:generar('Caliza_Altura.png',relieve)}
writeFileSync(resolve(out,'Caliza.json'),JSON.stringify(informe,null,2)+'\n')
console.log(informe)
const suave=caliza(n,true)
const cal={n,periodo_m:suave.periodo,relieve_m:suave.escalaRelieve,multiplicador:1.12,codificacion:'RGB8 lineal. UV glTF / 3. Multiplicar color por COLOR_0 y 1,12. Altura de sombreado. Alzado de estudio con la junta rebajada.',
 color:generar('Enrasada_Color.png',suave.color),altura:generar('Enrasada_Altura.png',suave.relieve)}
writeFileSync(resolve(out,'Enrasada.json'),JSON.stringify(cal,null,2)+'\n')
console.log(cal)
