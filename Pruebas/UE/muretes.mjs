// Convierte las opciones transitables en constantes de C++. Las posiciones
// de prueba son sintéticas y quedan fuera de los datos enviados al juego.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {F,L,G,aislado,lotesActivos} from '../../Arte/Subida/Ladera/banco.mjs'
const ruta=s=>new URL('../../'+s,import.meta.url)
const leer=s=>JSON.parse(readFileSync(ruta(s)))
const sha=s=>createHash('sha256').update(readFileSync(ruta(s))).digest('hex')
const guardar=(s,t)=>{
 if(process.argv.includes('--comprobar'))assert.equal(readFileSync(ruta(s),'utf8')===t,true,'Regenerar '+s)
 else writeFileSync(ruta(s),t)
}
assert.equal(L.PLANO,10)
assert.equal(aislado,process.argv.includes('--aislado'))
const C=leer('PrototipoWeb/control.json')
assert.equal(C.radioElvira,.275)
assert.equal(C.radioMula,.57)
const numero=x=>{assert(Number.isFinite(x));return String(x)}
const punto=([e,n],z=0)=>'P{'+[n*100,e*100,z*100].map(numero).join(',')+'}'
const caja=v=>'{'+punto([v.x0,v.y0])+','+punto([v.x1,v.y1])+'}'
const lineas=[
 '// Generado por Pruebas/UE/muretes.mjs. Ejes de Unreal en cm, norte y este.',
 '// Coordenadas locales de EPSG:25830 con origen 437250, 4572050, 900.',
 '// Cálculo para reapoyar guardados previos a la revisión 10.',
 '// Migración SHA-256 '+sha('Arte/Subida/Ladera/salvar.js'),
 'inline constexpr P Carro='+punto(G.places.corral)+';'
]
const tablas=[]
const tabla=(tipo,nombre,lista)=>{
 assert(lista.length>0)
 lineas.push('inline constexpr '+tipo+' '+nombre+'[]={',...lista.map(s=>'    '+s+','),'};')
}
for(const l of lotesActivos){
 const id=l.id
 assert(['Margen','Curva','Peana'].includes(id))
 const banco=[F.candidatos(l,0),F.candidatos(l,1)]
 const nombre=k=>(k?'Bestias':'Peatones')+id
 banco.forEach((v,k)=>{
   const filas=v.map(({q,z,lado,escalera,angulo})=>{
     assert(Math.abs(z-G.height(q))<1e-8&&[-1,0,1].includes(lado))
     assert(!k||!escalera)
     return '{'+punto(q,z)+','+lado+','+!!escalera+','+numero(angulo)+'}'
   })
   tabla('Destino',nombre(k),filas)
 })
 const vertices=[],anillos=[]
 for(const h of l.todas){
    assert(h.p.length>=3)
    const inicio=vertices.length
    vertices.push(...h.p.map(p=>punto(p)))
    anillos.push('{'+caja(h)+',Vertices'+id+'+'+inicio+','+h.p.length+'}')
 }
 tabla('P','Vertices'+id,vertices)
 tabla('Muro','Anillos'+id,anillos)
 tablas.push('{Borde::'+id+','+caja(l.limites)+',Anillos'+id+','+l.nuevas.length+','+anillos.length+
   ',{'+nombre(0)+','+nombre(1)+'},{'+banco[0].length+','+banco[1].length+'}}')
 console.log('   '+id+' · '+l.nuevas.length+' huellas, '+l.anteriores.length+' anillos previos. '+banco.map(x=>x.length).join(' y ')+' destinos.')
}
assert(tablas.length>=2)
tabla('Lote','Lotes',tablas)
guardar('Source/Sepulveda/Nucleo/Muretes.inl',lineas.join('\n')+'\n')
const casos=process.env.MURETES_PRUEBAS?JSON.parse(readFileSync(process.env.MURETES_PRUEBAS)):leer('Arte/Subida/Ladera/Partidas.json')
const grupos=new Set(),datos=[String(casos.length)]
for(const {grupo,ramal,p,m,ma,z,tras}of casos){
 grupos.add(grupo)
 const d=[+ramal,+tras.ajuste,ma,tras.ma,...[p,m,tras.p,tras.m].flatMap(([e,n])=>[100*n,100*e]),...z.map(k=>k*100)]
 assert(d.length===14&&d.every(Number.isFinite))
 datos.push(d.join(' '))
}
assert(casos.length>=7000&&grupos.size>=6)
guardar('Pruebas/UE/muretes.txt',datos.join('\n')+'\n')
console.log('   Plano 10 · '+casos.length+' guardados con resultado de referencia, '+grupos.size+' grupos.')
