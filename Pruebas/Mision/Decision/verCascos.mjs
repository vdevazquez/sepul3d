// Ensayo de la transición de marcha al reposo. Simula la sombra que dejó
// el último paso antes de pulsar E y mide de nuevo tras dibujar el porte.
import {montar,caso,huella} from '../../Porte/mesa.mjs'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {iniciarPorte} from '../../../PrototipoWeb/porte.js'
import {apoyar,huellaSombra} from '../../../PrototipoWeb/sombraContacto.js'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const raiz=process.env.MANIOBRAS
assert(raiz,'Indicar MANIOBRAS con las cuatro partidas y sus fichas de postura')
const leer=f=>readFileSync(new URL(f,import.meta.url))
const sha=x=>createHash('sha256').update(x).digest('hex')
const lector=Function('return ('+leer('cascos.js')+'\n)')()
const fuentes=['verCascos.mjs','cascos.js','../../Porte/mesa.mjs',
    ...['figuras','porte','pisadas','sombraContacto'].map(k=>'../../../PrototipoWeb/'+k+'.js')]
const versiones=()=>Object.fromEntries(fuentes.map(f=>[f,sha(leer(f))]))
const datos={plataforma:'Node '+process.version,fuentes:versiones(),hz:60,maniobras:{},
    alcance:'Cada muestra reproduce la transición desde el último paso registrado antes de E. Se mide en planta el desvío de las cuatro marcas enviadas al sombreador respecto de los cascos, sin lectura de píxeles.'}
for(const num of [1,2])for(const cargar of [true,false]){
    const c=caso(num,cargar),k=c.tipo
    const postura=readFileSync(raiz+'/'+k+'_Postura.json')
    const f=JSON.parse(postura)
    assert.equal(f.partida,sha(readFileSync(raiz+'/'+k+'.json')))
    function optima(stage,w,id,carga){
        const o=stage.nodes.mula
        const sh=huellaSombra(o,1.7,1.7*1.65)
        stage.shadows={mula:sh}
        stage.scene.add(sh)
        return iniciarPorte(stage,w,id,carga)
    }
    const m=montar(c,{optima})
    try{
        const {stage,d,w,p}=m,o=stage.nodes.mula,sh=stage.shadows.mula
        const resumen=datos.maniobras[k]={html:f.html,partida:huella(c.estado),postura:sha(postura),
            velocidad_mula_m_s:f.marcha.ms,muestras:0,marcas:0,fuera_de_un_mm:0,error_maximo_mm:0,
            muestras_sin_sombra:0}
        for(let i=0;i<=Math.ceil(p.duracion*60);i++){
            const suelo=situar(o,d.m,d.ma)
            o.userData.animate(d.t,f.marcha.ms,w.state.carga,d.s.ramal,suelo,d.s.sacos)
            apoyar(sh,o,suelo)
            m.operar(Math.min(p.duracion,i/60))
            const b=lector(stage)
            assert(b.mula)
            resumen.muestras++
            resumen.marcas+=b.error_mm.length
            if(!b.sombra)resumen.muestras_sin_sombra++
            resumen.fuera_de_un_mm+=b.error_mm.filter(x=>x>1).length
            resumen.error_maximo_mm=Math.max(resumen.error_maximo_mm,...b.error_mm)
            if(i===Math.round(p.duracion*30))resumen.mitad=b
        }
    }finally{m.terminar()}
}
assert.deepEqual(versiones(),datos.fuentes)
console.log(JSON.stringify(datos,null,2))
