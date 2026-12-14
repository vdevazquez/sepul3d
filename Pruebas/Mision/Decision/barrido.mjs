// Proyección de mallas en la mesa de ensayo de Node. Los mismos grupos se
// comprueban en el navegador mediante gesto.py o tension.py con --siluetas.
import {montar,caso,huella} from '../../Porte/mesa.mjs'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {parseArgs} from 'node:util'
import assert from 'node:assert/strict'

const {values}=parseArgs({options:{
  hz:{type:'string',default:'10'},
  ancho:{type:'string',default:'1152'},
  suave:{type:'boolean',default:false},
}})
const hz=Number(values.hz),ancho=Number(values.ancho),alto=ancho*9/16
assert([5,10,15,20,30,60].includes(hz))
assert(Number.isInteger(alto))
const leer=src=>readFileSync(new URL(src,import.meta.url))
const sha=src=>createHash('sha256').update(leer(src)).digest('hex')
const fuentes=['siluetas.js','barrido.mjs','../../Porte/mesa.mjs',
  ...['figuras','porte','cederPaso','pisadas','motor','geo'].map(n=>'../../../PrototipoWeb/'+n+'.js')]
const versiones=()=>Object.fromEntries(fuentes.map(s=>[s,sha(s)]))
const inicial=versiones()
const proyectar=Function('return ('+leer('siluetas.js')+'\n)')()(ancho,alto)
const datos={plataforma:'Node '+process.version,fuentes:inicial,hz_geometria:hz,siluetas:[ancho,alto],
    camara:values.suave?'suave':'normal',maniobras:{},contactos:{}}
for(const carga of [true,false])for(const numero of [1,2]){
    const c=caso(numero,carga),m=montar(c,{suave:values.suave})
    const tfin=m.p.duracion,gesto=m.p.inspeccion
    try{
        datos.maniobras[c.tipo]={partida:huella(c.estado),duracion_s:tfin,marcas:gesto.marcas}
        const lista=datos.contactos[c.tipo]=[]
        for(let i=0;i<=Math.ceil(hz*tfin);i++){
            const t=Math.min(tfin,i/hz)
            m.operar(t)
            lista.push({t,cerrar:gesto.cerrar,siluetas:proyectar(m.stage)})
        }
    }finally{m.terminar()}
}
assert.deepEqual(versiones(),inicial,'Han cambiado las fuentes durante la comprobación.')
console.log(JSON.stringify(datos))
