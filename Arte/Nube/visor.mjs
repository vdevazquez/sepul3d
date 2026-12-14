import {createRequire} from 'node:module'
const {build}=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url))('esbuild')
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const r=await build({absWorkingDir:process.cwd(),entryPoints:['visor.js'],nodePaths:['../../PrototipoWeb/node_modules'],bundle:true,loader:{'.xyzc':'base64'},write:false,minify:true,legalComments:'inline'})
writeFileSync('Nube2025.html',readFileSync('nube.html','utf8').replace('/*VISOR*/',()=>r.outputFiles[0].text.replaceAll('</script','<\\/script')))
