/** Registrar las fuentes ensayadas y rechazar un cambio a mitad de una serie. */
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
const piezas=['figuras','locomocion','actuacion','espera','vestuario','motor','viraje','pisadas','geo']
const datos=piezas.map(k=>new URL('../../../PrototipoWeb/'+k+'.js',import.meta.url))
datos.push(new URL('../../../PrototipoWeb/control.json',import.meta.url))
export function fuentes(extra){
    return Object.fromEntries([...datos,...extra.map(k=>new URL(k))].map(k=>
        [k.pathname.split('/').at(-1),createHash('sha256').update(readFileSync(k)).digest('hex')]))
}
export function guardar(nombre,registro,extra){
    assert.deepEqual(registro.firmas,fuentes(extra),'Cambió una fuente durante la comprobación')
    const archivo=process.env.SALIDA||new URL(nombre+'.json',import.meta.url)
    writeFileSync(archivo,JSON.stringify(registro,(k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n')
}
