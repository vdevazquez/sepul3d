import {createRequire} from 'node:module'
import {writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
const {build}=createRequire(new URL('../PrototipoWeb/package.json',import.meta.url))('esbuild')
const sitio=fileURLToPath(new URL('../PrototipoWeb/',import.meta.url))
const dest=fileURLToPath(new URL('../Arte/Callejero/',import.meta.url))
mkdirSync(dest,{recursive:true})
const res=await build({stdin:{resolveDir:sitio,contents:`
import {inventario}from'./fachadas.js'
import expedita from '../Arte/Subida/PNOA_expedita_2025.jpg'
const mostrar=inventario({sinJuego:true,expedita})
mostrar.abrir([19,-43])
if(location.hash){const k=document.getElementById('facBuscar');k.value=decodeURIComponent(location.hash.slice(1));k.dispatchEvent(new Event('input'))}
`},bundle:true,minify:true,write:false,target:'es2022',loader:{'.jpg':'dataurl','.html':'text'}})
const doc=`<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sepúlveda · Fichas de calle</title>
<style>body{margin:0;overscroll-behavior:none;overflow:hidden;background:#163b3d;}</style><body><script>`+res.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script></body></html>'
writeFileSync(dest+'Fachadas.html',doc)
console.log(Buffer.byteLength(doc)+' bytes. Abre Fachadas.html para la visita de campo.')
