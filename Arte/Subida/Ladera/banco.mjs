// En memoria, para comprobar un plano 9 anterior y un plano 10 sin cambiar archivos del prototipo.
import {registerHooks} from 'node:module'
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {pathToFileURL} from 'node:url'
export const dir=s=>new URL(s,import.meta.url),web=s=>dir('../../../PrototipoWeb/'+s)
export const texto=p=>read(p,'utf8'),leer=p=>JSON.parse(read(p)),sha=p=>createHash('sha256').update(read(p)).digest('hex')
const desde=web('contornos.json'),actual=leer(desde)
const lotes=['Margen','Curva','Peana']
const anterior=actual.filter(e=>!lotes.includes(e.id))
const fuentes=[['Margen',dir('prismas_ladera.json')],['Curva',dir('../../Referencias/Alfonso/Prismas.json')]]
fuentes.push(['Peana',process.env.PEANA?pathToFileURL(process.env.PEANA):dir('../../Referencias/Alfonso/PrismasPeana.json')])
export const nuevas=fuentes.flatMap(([id,p])=>leer(p).map(v=>({...v,id})))
const soloEnsayo=process.argv.includes('--aislado')
export const aislado=soloEnsayo||!actual.some(v=>v.id==='Margen')
if(!aislado)for(const id of lotes){
 const f=v=>v.filter(e=>e.id===id).map(e=>[e.puntos,e.Zinferior,e.Zsuperior])
 assert.deepEqual(f(actual),f(nuevas))
}
export const cambio=original=>{
 let s=original
 if(s.includes('salvarMuretes')&&s.includes('const PLANO=10'))return s
 const marca='const separados=!d.s.ramal'
 assert(s.includes(marca)&&s.includes('const PLANO=9'))
 s="import {salvarMuretes} from '../Arte/Subida/Ladera/salvar.js'\n"+s
 return s.replace('const PLANO=9','const PLANO=10').replace('6,7,8].includes(d.plano)','6,7,8,9].includes(d.plano)')
 .replace(marca,`const muretes=salvarMuretes(d)
 if(d.plano===9){d.plano=PLANO;return muretes}
 ${marca}`).replace('const cambio=fernan||','const cambio=muretes||fernan||')
}
const previo=web('geo.js?plano9'),antiguo=web('contactoMula.js?plano9')
const hook=registerHooks({load(url,c,next){
 if(url===previo.href){
   const source=texto(web('geo.js')).replace("import contornos from './contornos.json' with {type:'json'}",'const contornos='+JSON.stringify(anterior))
   assert(source.includes('const contornos='))
   return {format:'module',source,shortCircuit:true}
 }
 if(url===antiguo.href){
   const source=texto(web('contactoMula.js')).replaceAll("'./geo.js'","'./geo.js?plano9'")
   return {format:'module',source,shortCircuit:true}
 }
 if(aislado&&url===desde.href)return {format:'json',source:JSON.stringify([...anterior,...nuevas]),shortCircuit:true}
 if(aislado&&url===web('continuidad.js').href)return {format:'module',source:cambio(texto(web('continuidad.js'))),shortCircuit:true}
 return next(url,c)
}})
export const antes=await import(previo),cuelloAntes=await import(antiguo)
export const G=await import(web('geo.js')),A=await import(web('contactoMula.js')),M=await import(web('motor.js'))
export const F=await import(dir('salvar.js')),L=await import(web('continuidad.js'))
hook.deregister()
export const lotesActivos=F.lotesMuretes()
export const sumas=Object.fromEntries(['geo.js','motor.js','continuidad.js','contactoMula.js','contornos.json','../Arte/Subida/Ladera/salvar.js','../Arte/Subida/Ladera/prismas_ladera.json','../Arte/Referencias/Alfonso/Prismas.json','../Arte/Referencias/Alfonso/PrismasPeana.json'].map(k=>[k,sha(web(k))]))
export function guardar(nombre,y,compacto=false){
 if(!process.argv.includes('--guardar'))return
 const fichero=process.env.SALIDA?pathToFileURL(process.env.SALIDA+'/'+nombre):dir(nombre)
 write(fichero,JSON.stringify(y,null,compacto?undefined:1)+'\n')
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
 for(const l of lotesActivos){
   const t=performance.now()
   const p=F.candidatos(l,0),m=F.candidatos(l,1)
   console.log(l.id,l.nuevas.length,'previos',l.anteriores.length,'destinos',p.length,m.length,'ms',Math.round(performance.now()-t),p.filter(v=>v.escalera).length,m.filter(v=>v.lado===1).length)
   for(const v of l.nuevas){
    const cc=v.p.reduce((s,p,i)=>{const a=v.p[(i+1)%v.p.length];return s+p[0]*a[1]-p[1]*a[0]},0)
    assert(cc>0)
   }
 }
 assert.equal(L.PLANO,10)
 console.log('Plano',L.PLANO,'aislado',aislado)
}
