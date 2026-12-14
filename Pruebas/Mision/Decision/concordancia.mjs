// ¿Se mantiene el encuadre del banco de pruebas al mover los sacos en el HTML?
// Comparar áreas, nunca confundir igualdad de recuentos con igualdad de imágenes.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {join} from 'node:path'
import assert from 'node:assert/strict'

const [recorrido,barrido,carpeta]=process.argv.slice(2)
assert(carpeta,'Se necesitan Recorrido.json de tensión, el barrido normal a 60 Hz y sus cuatro partidas.')
const sha=x=>createHash('sha256').update(x).digest('hex')
const registro=readFileSync(recorrido),serie=readFileSync(barrido)
const juego=JSON.parse(registro),mesa=JSON.parse(serie)
assert(juego.apta&&juego.ruta==='pacto'&&juego.fps_salida===60&&juego.siluetas)
assert(mesa.hz_geometria===60&&mesa.camara==='normal')
assert.deepEqual(juego.siluetas,mesa.siluetas)
assert.equal(juego.controles['siluetas.js'],mesa.fuentes['siluetas.js'])
const resultado={html:juego.html,registro:sha(registro),barrido:sha(serie),resolucion:juego.siluetas,
    hz_juego:juego.hz_geometria,hz_mesa:mesa.hz_geometria,maniobras:{},
    criterio:'Comparación del número de píxeles de las mallas en el HTML y en la escena de Node, en los mismos pasos de simulación. Se contrastan la proyección aislada y la superficie que queda visible. Los recuentos iguales no implican coincidencia de las posiciones de los píxeles.'}
function comparar(a,b,nombre){
    const r={iguales:0,diferencia_maxima:0,instante_s:null,diferencia_media:0}
    for(let i=0;i<a.length;i++){
        const x=nombre(a[i]),y=nombre(b[i]),d=Math.abs(x-y)
        assert(Number.isFinite(d))
        if(!d)r.iguales++
        r.diferencia_media+=d/a.length
        if(d>r.diferencia_maxima){
            r.diferencia_maxima=d
            r.instante_s=a[i].t
            r.juego=x
            r.mesa=y
        }
    }
    r.diferencia_media=+r.diferencia_media.toFixed(5)
    return r
}
for(const id of ['cargarS1','descargarS1','cargarS2','descargarS2']){
    const datos=readFileSync(join(carpeta,id+'.json'))
    assert.equal(sha(datos),juego.maniobras[id].partida,id)
    assert.equal(sha(JSON.stringify(JSON.parse(datos))),mesa.maniobras[id].partida,id)
    const a=juego.contactos[id],b=a.map(p=>mesa.contactos[id][Math.round(p.t*60)])
    const total=Math.ceil(mesa.maniobras[id].duracion_s*60)-1
    const paso=60/juego.hz_geometria
    assert.equal(a.length,Math.ceil(total/paso),id)
    for(let i=0;i<a.length;i++){
        const instante=Math.min((i+1)*paso,total)/60
        assert(Math.abs(a[i].t-instante)<.000051&&Math.abs(b[i].t-instante)<1e-8,id+' a '+instante)
        assert(Math.abs(a[i].cerrar-b[i].cerrar)<.000051,id+' a '+instante)
    }
    const salida=resultado.maniobras[id]={partida:sha(datos),muestras:a.length,partes:{}}
    for(const k of Object.keys(a[0].siluetas.partes)){
        salida.partes[k]={}
        for(const m of ['aislada','visible']){
            const ver=x=>x.siluetas.partes[k][m]
            salida.partes[k][m]=comparar(a,b,ver)
        }
    }
}
console.log(JSON.stringify(resultado,null,1))
