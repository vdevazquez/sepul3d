// Contraste independiente con el cálculo que utiliza la página. Lee solo
// las cabeceras de VIS1 y los tres paños marcados, sin duplicar la ciudad.
import {openSync,readSync,closeSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {superficieLosa,uvLosa} from '../../PrototipoWeb/losas.js'
import {superficiePlaza,uvPlaza} from '../../PrototipoWeb/adoquin.js'

const origen = new URL('./Adoquin.json', import.meta.url)
const ficha = JSON.parse(readFileSync(origen,'utf8'))
const trigo=JSON.parse(readFileSync(new URL('./AtlasTrigo.json',import.meta.url),'utf8'))
function comparar({w,h,color,relieve,escala},meta){
  assert.equal(w,meta.origen.w)
  assert.equal(h,meta.origen.h)
  assert.equal(escala,meta.origen.altura_m)
  const rgb=Buffer.alloc(3*w*h), altura=Buffer.alloc(w*h), rugosidad=Buffer.alloc(w*h)
  for(let i=0;i<w*h;++i){
    rgb[3*i]=color[4*i]
    rgb[3*i+1]=color[4*i+1]
    rgb[3*i+2]=color[4*i+2]
    altura[i]=relieve[4*i]
    rugosidad[i]=relieve[4*i+1]
    color[4*i+3]=rugosidad[i]
  }
  const sha=b=>createHash('sha256').update(b).digest('hex')
  assert.equal(sha(rgb),meta.color_rgb8)
  assert.equal(sha(altura),meta.altura_g8)
  assert.equal(sha(rugosidad),meta.rugosidad_g8)
  assert.equal(sha(color),meta.rgba8)
}
comparar(superficiePlaza(),ficha)
comparar({...superficieLosa(),escala:.006},trigo)
const cuenta={P01:0,P05:0,T01:0}
let error=0
const fd=openSync(new URL('../../Content/Datos/Ensayos.spl',import.meta.url),'r')
function bloque(offset,n) {
  const dst=Buffer.alloc(n)
  assert.equal(readSync(fd,dst,0,n,offset),n)
  return dst
}
try {
  const inicio=bloque(0,8)
  assert.equal(inicio.subarray(0,4).toString(),'VIS1')
  let pos=8
  for(let i=0;i<inicio.readUInt32LE(4);++i){
    const sec=bloque(pos,24)
    const n=sec.readUInt32LE(4), caras=sec.readUInt32LE(8), marca=sec[15]
    // Los paños de fábrica del Regidor (16) y del Castillo (17) se
    // comprueban en mortero.py. Las bandas T02 (15) y BA01 (18) en bandas.mjs.
    if ([5,12,16,17].includes(marca)) assert.notEqual(sec.readUInt32LE(0),2003)
    else if ([6,7,8,9,10,11,13,14,15,18].includes(marca)) assert.equal(sec.readUInt32LE(0),2003)
    else if (marca>=2) {
      assert.equal(sec.readUInt32LE(0),2003)
      assert([2,3,4].includes(marca))
      const id=marca===4?'T01':marca===2?'P01':'P05'
      const datos=bloque(pos+24,36*n)
      for(let j=0;j<36*n;j+=36){
        const x=datos.readFloatLE(j),y=datos.readFloatLE(j+4)
        const [u,v]=id==='T01'?uvLosa(x,y):uvPlaza(id,x,y)
        const du=datos.readFloatLE(j+24)-u
        // DataTexture.flipY en Three.js y origen superior izquierdo en UE.
        const dv=datos.readFloatLE(j+28)-(1-v)
        const plano=id==='T01'?trigo.origen:ficha.origen[id]
        error=Math.max(error,1000*Math.hypot(du*plano.ancho_m,dv*plano.fondo_m))
      }
      cuenta[id]+=n
    }
    pos+=24+36*n+12*caras
  }
} finally { closeSync(fd) }
assert(cuenta.P01>0 && cuenta.P05>0 && cuenta.T01>0 && error<.01)
console.log('   España y Trigo · los cuatro canales del adoquín y las losas coinciden entre Three.js y UE. '+
  (cuenta.P01+cuenta.P05+cuenta.T01)+' coordenadas UV cotejadas, diferencia máxima de '+error.toFixed(5)+' mm.')
