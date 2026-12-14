import {fileURLToPath} from 'node:url';
import {writeFileSync} from 'node:fs';
import {req,web,fuente,arte} from './original.mjs';
const carpeta=fileURLToPath(web);
const resultado=await req('esbuild').build({
 entryPoints:[fileURLToPath(new URL('./escena.js',import.meta.url))],nodePaths:[carpeta+'node_modules'],
 plugins:[{name:'control',setup(b){
    b.onResolve({filter:/\/figuras\.js$/},()=>({path:'arte',namespace:'vestuario'}));
    b.onLoad({filter:/.*/,namespace:'vestuario'},()=>({resolveDir:carpeta,loader:'js',contents:arte}));
    b.onResolve({filter:/figuras-control$/},()=>({path:'base',namespace:'control'}));
    b.onLoad({filter:/.*/,namespace:'control'},()=>({resolveDir:carpeta,loader:'js',contents:fuente}));
 }}],
 write:false,bundle:true,format:'iife',target:'es2022',minify:true,legalComments:'inline'
});
writeFileSync(process.argv[2],resultado.outputFiles[0].text);
