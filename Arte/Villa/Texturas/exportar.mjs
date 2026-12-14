// node Arte/Villa/Texturas/exportar.mjs [directorio] [lado]. Datos lineales RGB8 sin gamma.
import {caliza} from '../../../PrototipoWeb/caliza.js'
import {enlucido,asfalto,peto,pretil,arido,escarpe,barro,revoco,silleria,loseta,empedrado,rodadura,pradera} from './muestras.mjs'
import {writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {deflateSync} from 'node:zlib'
const n=Number(process.argv[3]||768)
if(!Number.isSafeInteger(n)||n<64||n>3072)throw Error('Resolución incorrecta')
const destino=process.argv[2]||fileURLToPath(new URL('.',import.meta.url))
mkdirSync(destino,{recursive:true})
const suma=p=>createHash('sha256').update(p).digest('hex')
const u32=x=>{let b=Buffer.alloc(4);b.writeUInt32BE(x>>>0);return b}
function crc(b){
 let m=0xffffffff
 for(const x of b){
   m=(m^x)>>>0
   for(let j=0;j<8;j++)m=(m>>>1)^((m&1)?0xedb88320:0)
 }
 return ~m
}
function parte(t,data){
 const b=Buffer.concat([Buffer.from(t),data])
 return Buffer.concat([u32(data.length),b,u32(crc(b))])
}
function png(p){
 const raw=Buffer.alloc(n*(1+n*3))
 for(let i=0,k=0;i<n;i++){
   raw[k++]=1
   for(let j=0;j<n;j++)for(let b=0;b<3;b++){
      const a=(i*n+j)*4+b
      raw[k++]=p[a]-(j?p[a-4]:0)
   }
 }
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    parte('IHDR',Buffer.concat([u32(n),u32(n),Buffer.from([8,2,0,0,0])])),
    parte('IDAT',deflateSync(raw,{level:9})),parte('IEND',Buffer.alloc(0))])
}
const tabla={licencia:'Patrones originales. Los espesores texturales y colores son aproximaciones sin valor de levantamiento.',
   espacio:'RGB lineal multiplicativo. R altura, G rugosidad, B oclusión en el segundo mapa. UV en metros. Valores de color sin irradiación.',
   muestras:{}}
function cal(n,clara=false){
 const t=caliza(n,clara)
 for(let i=0;i<t.relieve.length;i+=4){
   t.relieve[i+1]=222
   t.relieve[i+2]=255
 }
 return {...t,x:t.periodo,y:t.periodo,distancia:t.escalaRelieve,media:1/(clara?1.12:1.34)}
}
for(const [nombre,f]of Object.entries({'Enlucido de nave':enlucido,Asfalto:asfalto,'Peto de patio':peto,Revoco:revoco,Teja:barro,Escarpe:escarpe,'Árido lavado':arido,'Cal de pretil':pretil,'Firme claro':rodadura,'Parterre':pradera,'Sillería':silleria,'Adoquín de Campo':loseta,'Patio del ábside':empedrado,'Mampostería':cal,'Mampostería clara':n=>cal(n,true)})){
 const m=f(n)
 const registrar=canal=>{
   const archivo=nombre+'_'+canal+'.png',p=png(m[canal])
   writeFileSync(join(destino,archivo),p)
   return {archivo,bytes:p.length,sha256:suma(p),pixeles_rgba:suma(m[canal])}
 }
 tabla.muestras[nombre]={n,x:m.x,y:m.y,distancia:m.distancia,media:m.media,color:registrar('color'),relieve:registrar('relieve')}
}
const calizaA=tabla.muestras['Sillería']
tabla.muestras['Sillería fina']={...calizaA,x:calizaA.x*.25/.311,y:14*.25}
writeFileSync(join(destino,'Materiales.json'),JSON.stringify(tabla,null,2)+'\n')
