// Un remiendo ausente puede cambiar qué lado elige la mula sin que se
// detecte una colisión. Cotejar todas las caras con la marcha del navegador.
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {marchaFaces,marchaVertices,bordeCells,bordeZ} from '../../PrototipoWeb/borde.js'
import {height,cuadricula} from '../../PrototipoWeb/geo.js'

const b=readFileSync(new URL('../../Content/Datos/Borde.spl',import.meta.url))
const u=i=>b.readUInt32LE(i)
const nc=u(4),nv=u(8),nt=u(12)
const inicio=16+8*nc,caras=inicio+12*nv
assert.equal(b.subarray(0,4).toString(),'BOR1')
assert.equal(nc,bordeCells.size)
assert.equal(nt,marchaFaces.length)
assert.equal(b.byteLength,caras+16*nt)
const celdas=new Set()
for(let j=16;j<inicio;j+=8)celdas.add(u(j)*1000+u(j+4))
assert.deepEqual(celdas,bordeCells)
const vistos=new Set()
for(const [i,t] of marchaFaces.entries()){
    const offset=caras+i*16
    assert.equal(u(offset+12),t[3])
    for(let k=0;k<3;k++){
        const j=u(offset+4*k)
        assert(j<nv)
        vistos.add(j)
        for(let eje=0;eje<3;eje++)assert.equal(b.readFloatLE(inicio+j*12+4*eje),
            marchaVertices[t[k]][eje], 'Cara '+i+', punto '+k+', eje '+eje)
    }
}
assert.equal(vistos.size,nv)
// Dos propuestas que daban resultados distintos en soportal.cpp, índices 1088 y 6407.
// En ambos casos la muestra a 35 cm tras el eje cae dentro de Pie0762.
const puestos=[[78.98631440904444,-46.10809090309336,-.2646211116312759],[79.291787882983,-46.2845408498974,.17782093911]]
for(const [este,norte,a] of puestos){
    const x=este-.35*Math.sin(a),y=norte-.35*Math.cos(a)
    assert.notEqual(bordeZ(x,y),undefined)
    assert.equal(height([x,y]),bordeZ(x,y))
    assert(Math.abs(height([x,y])-cuadricula([x,y]))>1.e-5)
}
console.log('155 OK  BOR1 de marcha ·',nc,'celdas,',nv,'vértices y',nt,'caras con igual material, vértices y orientación. Dos posiciones del soportal de España 18.')
