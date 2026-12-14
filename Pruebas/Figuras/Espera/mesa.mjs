import {createRequire} from 'node:module'
import {readFileSync,writeFileSync}from'node:fs'
import {fileURLToPath}from'node:url'
const web=fileURLToPath(new URL('../../../PrototipoWeb/',import.meta.url))
const d=s=>new URL(s,import.meta.url)
const {build}=createRequire(web+'/package.json')('esbuild')
const q=await build({
 absWorkingDir:web,
 plugins:[{name:'mesa',setup(b){
  b.onLoad({filter:/\/geo\.js$/},()=>({loader:'js',contents:'export const height=()=>0;'}))
  b.onLoad({filter:/\/borde\.js$/},()=>({loader:'js',contents:'export const bordeApoyo=()=>undefined,bordeCells=new Set(),bordeFaces=[],bordeVertices=[];'}))
 }}],
 stdin:{loader:'js',resolveDir:web,contents:readFileSync(d('mesa.js'),'utf8')},minify:true,bundle:true,write:false,target:'es2022'
})
writeFileSync(d('Mesa.html'),'<html><meta charset="utf-8"><body style="margin:0"><script>'+q.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script></body></html>')
