/** Empaqueta el banco en memoria. Usa las mismas clases y el reloj de las tomas. */
import {createRequire} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
const d=new URL('.',import.meta.url)
const requireWeb=createRequire(new URL('../../../PrototipoWeb/package.json',d))
const reloj=readFileSync(new URL('../../AudioToma.js',d),'utf8')
const result=await requireWeb('esbuild').build({bundle:true,write:false,minify:true,target:'es2022',
 stdin:{resolveDir:fileURLToPath(d),contents:'window.instalarReloj='+reloj+'\n;import "./ensayo.js"'}})
writeFileSync(process.argv[2],result.outputFiles[0].text)
