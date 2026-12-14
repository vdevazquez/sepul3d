// Las manos se expresan respecto al codo en NEU y cm. La manga es una
// superficie dinámica. Solo se fijan su topología, trama y color.
import {strict as assert} from 'node:assert'
import {writeFileSync,readFileSync} from 'node:fs'
import {caso,montar,V} from '../Porte/mesa.mjs'

const ruta=new URL('../../Source/Sepulveda/Nucleo/PatronPorte.inl',import.meta.url)
const m=montar(caso(1,true))
const n=x=>{assert.ok(Number.isFinite(x));return String(+x.toFixed(9))}
const grupo=v=>'{'+v.map(n).join(',')+'}'
const texto=['// Generado por Pruebas/UE/mangas.mjs. Coordenadas de hueso en cm y trama en m.',
    'inline constexpr Punto Puntadas[]={']
const caras=[]
const forma=[]
function leer(t,guardar){
    m.operar(t)
    let inicio=0
    const q=[]
    for(const palma of m.actor.userData.palmas){
        for(const [i,o] of [palma.parent.parent,palma.parent].entries()){
            const {position:p,hilo:h,color:c}=o.geometry.attributes
            assert.equal(o.material.side,0)
            assert.equal(p.count,i?368:544)
            assert.equal(p.count,c.count)
            assert.equal(p.count,h.count)
            assert.equal(o.geometry.index.count,i?2124:3252)
            for(let k=0;k<p.count;k++){
                const v=V().fromBufferAttribute(p,k)
                const hueso=i?[-100*v.z,100*v.x,100*v.y]:[0,0,0]
                const trama=Array.from(h.array.slice(4*k,4*k+4))
                const color=Array.from(c.array.slice(3*k,3*k+3),x=>Math.round(255*Math.max(0,Math.min(x,1))))
                const punto='{'+grupo(hueso)+','+grupo(trama)+','+color.join(',')+'}'
                if(guardar)texto.push('    '+punto+',')
                q.push(punto)
            }
            const indices=Array.from(o.geometry.index.array)
            assert.ok(indices.every(k=>k>=0&&k<p.count))
            if(guardar)caras.push(...indices.map(k=>k+inicio))
            inicio+=p.count
        }
    }
    if(guardar)forma.push(...q)
    else assert.deepEqual(q,forma)
}
leer(0,true)
for(const t of [.5,.76667,.932,1.35,1.87,4,8.29,m.p.duracion])leer(t,false)
m.terminar()
texto.push('};','inline constexpr std::uint16_t Triangulos[]={')
for(let i=0;i<caras.length;i+=18)texto.push('    '+caras.slice(i,i+18).join(',')+',')
texto.push('};')
const contenido=texto.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(ruta,'utf8'),contenido)
else writeFileSync(ruta,contenido)
console.log('152 OK  Dos mangas y dos manos de carga ·',forma.length,'vértices y',caras.length/3,'triángulos. Patrón invariable en nueve posturas.')
