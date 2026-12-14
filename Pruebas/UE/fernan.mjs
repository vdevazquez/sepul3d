// Convierte los dos bancos de destinos de la calle de Fernán González en
// constantes C++ independientes de Node. No incrusta perfiles de jugador.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {PLANO,adaptarPlano} from '../../PrototipoWeb/continuidad.js'
import {height,dist,parts,cuadricula,clear,wall} from '../../PrototipoWeb/geo.js'
import {afectaFernan} from '../../PrototipoWeb/recuperarFernan.js'
import {estorbaLevante} from '../../PrototipoWeb/recuperarLevante.js'
import {candidatos} from '../Figuras/Fernan/candidatos.mjs'
const ruta=s=>new URL('../../'+s,import.meta.url)
const leer=s=>JSON.parse(readFileSync(ruta(s)))
const sha=s=>createHash('sha256').update(readFileSync(ruta(s))).digest('hex')
const contornos=leer('PrototipoWeb/contornos.json')
const perfil='Arte/Referencias/mobiliario_fernan12.json'
const muebles=leer(perfil)
const frentes=contornos.filter(e=>e.id==='Fernan12')
const mostrar=(s,t)=>{
 if(process.argv.includes('--comprobar'))assert(readFileSync(ruta(s),'utf8')===t,'Regenerar '+s)
 else writeFileSync(ruta(s),t)
}
assert.equal(PLANO,10)
assert.equal(muebles.length,9)
assert.equal(frentes.length,muebles.length)
for(const [i,f] of frentes.entries()){
 assert.deepEqual(f.puntos,muebles[i].puntos)
 assert.equal(f.Zinferior,muebles[i].Zinferior)
 assert.equal(f.Zsuperior,muebles[i].Zsuperior)
 assert.equal(f.puntos.length,4)
}
const numero=x=>{assert(Number.isFinite(x));return String(x)}
const punto=([e,n],z=0)=>'P{'+[n*100,e*100,z*100].map(numero).join(',')+'}'
const lineas=[
 '// Generado por Pruebas/UE/fernan.mjs. Ejes de Unreal en cm, norte y este.',
 '// Coordenadas locales de EPSG:25830 con origen 437250, 4572050, 900.',
 '// DGC 40227 y PNOA. Estudio provisional para la recuperación de posiciones.',
 '// Perfil SHA-256 '+sha(perfil),
 '// Rutina SHA-256 '+sha('PrototipoWeb/recuperarFernan.js'),
 'inline constexpr P Muros[][4]={',
 ...frentes.map(e=>'    {'+e.puntos.map(q=>punto(q)).join(',')+'},'),
 '};'
]
const tabla=(tipo,nombre,lista)=>{
 assert(lista.length>0)
 lineas.push('inline constexpr '+tipo+' '+nombre+'[]={',...lista.map(s=>'    '+s+','),'};')
}
const cercanas=(polys,extra=false)=>polys.flatMap(({puntos,Zinferior})=>{
 const lista=[]
 for(let i=0,j=puntos.length-1;i<puntos.length;j=i++){
  const a=puntos[j],b=puntos[i]
  if(Math.min(a[0],b[0])>-14||Math.max(a[0],b[0])< -39||Math.max(a[1],b[1])<58||
     Math.min(a[1],b[1])>85||dist(a,b)<1e-10)continue
  const tramo='Tramo{'+punto(a)+','+punto(b)+'}'
  lista.push(extra?'{'+tramo+','+numero(100*(Zinferior??-900))+'}':tramo)
 }
 return lista
})
const catastro=cercanas(parts.flatMap(([,anillos])=>anillos.map(puntos=>({puntos}))))
const otros=cercanas([...contornos,
 ...leer('Arte/Referencias/mobiliario_museo.json').map(puntos=>({puntos})),
 ...leer('Arte/Referencias/mobiliario_trigo.json')],true)
tabla('Tramo','Parcelas',catastro)
tabla('Equipo','Adiciones',otros)
const lista=[candidatos(0),candidatos(1)]
for(const [k,banco]of lista.entries()){
 assert(banco.length>20)
 const filas=banco.map(({q,z,lado,angulo})=>{
  assert(Math.abs(z-height(q))<1e-8&&Math.abs(lado)===1)
  return '{'+punto(q,z)+','+lado+','+numero(angulo)+'}'
 })
 tabla('Destino',k?'Bestias':'Peatones',filas)
}
lineas.push('inline constexpr double Antes[61][49]={')
for(let r=0;r<=60;r++){
 const fila=Array.from({length:49},(_,i)=>numero(100*cuadricula([-38+.5*i,86-.5*r])))
 lineas.push('    {'+fila.join(',')+'},')
}
lineas.push('};','')
mostrar('Source/Sepulveda/Nucleo/Fernan.inl',lineas.join('\n'))
console.log('   Fernán González 12 · '+catastro.length+' lados DGC y '+otros.length+' posteriores. '+lista.map(l=>l.length).join(' y ')+' destinos contrastados.')
const pruebas='Pruebas/Figuras/Fernan/Casos.json'
const casos=leer(pruebas),grupos=new Set(),tablaPrueba=[String(casos.length)]
assert.equal(sha('PrototipoWeb/recuperarFernan.js'),leer('Pruebas/Figuras/Fernan/Migracion.json').fuentes['recuperarFernan.js'])
for(const {grupo,ramal,p,m,ma,z,tras} of casos){
 grupos.add(grupo)
 const d=[+ramal,+tras.ajuste,ma,tras.ma,...[p,m,tras.p,tras.m].flatMap(([e,n])=>[100*n,100*e]),...z.map(k=>k*100)]
 assert(d.length===14&&d.every(Number.isFinite))
 tablaPrueba.push(d.join(' '))
}
assert(casos.length>=3600&&grupos.size>=9)
mostrar('Pruebas/UE/fernan.txt',tablaPrueba.join('\n')+'\n')
console.log('   Plano 9 · '+casos.length+' posiciones con el resultado de referencia, '+grupos.size+' grupos.')

// Ambos accesos en una misma copia del plano 7. Se reproducen los dos papeles
// y cuatro orientaciones de la muestra de control de Pruebas/dosCalles.mjs.
const pares=[],centro=({puntos:p})=>[0,1].map(k=>p.reduce((s,x)=>s+x[k],0)/p.length)
const este=contornos.filter(f=>f.id==='Levante').map(centro)
const agregar=(p,m,ma,ramal)=>{
 const d={p:p.slice(),m:m.slice(),lab:true,plano:7,s:{ramal},ma,trail:[]}
 assert(afectaFernan(p,m,ma,ramal)&&estorbaLevante(d)===!ramal)
 assert(adaptarPlano(d))
 assert(!afectaFernan(d.p,d.m,d.ma,ramal)&&!estorbaLevante(d))
 assert.equal(adaptarPlano(d),false)
 const c=[+ramal,ma,d.ma,...[p,m,d.p,d.m].flatMap(([e,n])=>[100*n,100*e])]
 pares.push(c.join(' '))
}
for(const u of frentes.map(centro))for(const v of este)for(const [p,m]of [[u,v],[v,u]])
 for(const ma of [0,Math.PI/2,Math.PI,-Math.PI/2]){
    if(wall(p,.2745,false)||wall(m,.5695,false))continue
    agregar(p,m,ma,false)
 }
const dobles=pares.length
assert.equal(dobles,leer('Pruebas/Web/dosCalles.json').casos)
assert.equal(dobles,396)
// Partidas en las que ambas raíces y los tres ejes de la mula están libres,
// pero el ramal atraviesa el nuevo pretil. Ninguna se usa como recorrido.
const indice=new Set()
for(let i=0;i<lista[0].length&&pares.length<dobles+128;i+=5){
 const a=lista[0][i],p=a.q
 for(const b of lista[1]){
    const m=b.q,l=dist(p,m)
    if(a.lado===b.lado||l<1.84||l>3.10||Math.abs(cuadricula(p)-cuadricula(m))>.6*l)continue
    if(!afectaFernan(p,m,b.angulo,true)||afectaFernan(p,m,b.angulo,false)||!clear(p,m,.09,false))continue
    const clave=[...p,...m].map(x=>Math.round(x*4)).join('/')
    if(indice.has(clave))continue
    agregar(p,m,b.angulo,true)
    indice.add(clave)
    break
 }
}
assert(pares.length-dobles>=32)
mostrar('Pruebas/UE/fernan_doble.txt',[String(pares.length),...pares,''].join('\n'))
console.log('   Dos calles · '+dobles+' dobles y '+(pares.length-dobles)+' para el ramal.')
