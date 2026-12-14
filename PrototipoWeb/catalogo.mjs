// Antes de empaquetar el prototipo se descubren los lotes de detalle de Blender.
// Cada lote indica expresamente las masas que oculta y los paramentos que conserva.
import {readFileSync,writeFileSync,readdirSync,existsSync} from 'node:fs'
import {join,relative,dirname,basename} from 'node:path'
import {fileURLToPath} from 'node:url'
const here=fileURLToPath(new URL('.',import.meta.url)),arte=join(here,'../Arte')
const json=f=>JSON.parse(readFileSync(f,'utf8'))
const manual=['Carcel','Norte','Castillo','Azogue','Museo','Trigo','Plaza821','Plaza834','Salvador']
const occupied=new Set([...json(join(arte,'Geometria/Techos/partes.json')),551,817,819,591,540,586,821,394,395,396])
const imports=[],catalog=[],collision=[]
const paths=readdirSync(arte,{withFileTypes:true}).filter(x=>x.isDirectory()).map(x=>join(arte,x.name)).flatMap(p=>readdirSync(p).filter(n=>n.endsWith('_ensayo.glb')).map(n=>join(p,n))).sort()
for(const path of paths){
 const k=basename(path,'_ensayo.glb')
 const file=path.replace(/\.glb$/,'.json')
 if(manual.includes(k)){
  if(k==='Salvador'){
   const modificado=join(arte,'Subida/Poniente/Salvador_H06.json')
   const mobiliario=join(dirname(modificado),json(modificado).mobiliario)
   if(mobiliario!==join(dirname(file),json(file).mobiliario))throw Error('Comprobar la colisión de poniente')
   const piezas=json(mobiliario)
   for(const p of piezas){
    if(!(p.Zsuperior>p.Zinferior&&p.puntos.length>=3))throw Error('Cotas del pilar de El Salvador')
    collision.push({...p,id:k})
   }
  }
  continue
 }
 if(!existsSync(file))throw Error('Falta manifiesto de '+k)
 const d=json(file),front=d.sustituye_visual,base=d.sobre_parte||[]
 const exento=!front?.length&&!base?.length
 if(!Array.isArray(front)||!Array.isArray(base)||exento&&!d.mobiliario)throw Error('Revisar manifiesto de '+k)
 for(const i of front){
  if(occupied.has(i))throw Error('Sustitución duplicada en '+k+', Parte_'+i)
  occupied.add(i)
 }
 const id='lote'+catalog.length
 imports.push('import '+id+' from '+JSON.stringify(relative(here,path).replaceAll('\\','/')))
 catalog.push('{id:'+JSON.stringify(k)+', glb:'+id+', partes:'+JSON.stringify(front)+', sobre:'+JSON.stringify(base)+'}')
 if(d.mobiliario){
  const objetos=json(join(dirname(file),d.mobiliario))
  if(exento&&!objetos.length)throw Error('Mobiliario sin contornos en '+k)
  for(const item of objetos){
   if(!Array.isArray(item.puntos)||item.puntos.length<3||!(item.alto>0))throw Error('Contorno de '+k)
   collision.push({...item,id:k})
  }
 }
}
const file=join(arte,'Subida/firme.json')
const firme=existsSync(file)?json(file):[]
writeFileSync(join(here,'lotes.js'),['// Generado por catalogo.mjs',...imports,'export const lotes=['+catalog.join(',\n')+']',''].join('\n'))
writeFileSync(join(here,'contornos.json'),JSON.stringify(collision)+'\n')
writeFileSync(join(here,'firme-subida.json'),JSON.stringify(firme)+'\n')
console.log(catalog.length+' lotes nuevos, '+collision.length+' obstáculos y '+firme.length+' tramos en subida.')
