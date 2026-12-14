/** Compilación temporal de Stage para poder inspeccionar cada instante sin alterar
 * el juego distribuido ni exponer los controles de prueba al jugador. */
import {createRequire} from 'node:module';
import {gzipSync} from 'node:zlib';
import {writeFileSync,readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const {build}=requireWeb('esbuild');
const result=await build({absWorkingDir:fileURLToPath(new URL('../../PrototipoWeb/',import.meta.url)),
 plugins:[{name:'mallas',setup(b){b.onLoad({filter:/\.glb$/},a=>({loader:'base64',contents:gzipSync(readFileSync(a.path))}))}}],
 stdin:{resolveDir:fileURLToPath(new URL('../../PrototipoWeb/',import.meta.url)),contents:`
 import {World} from './motor.js';
 import {Stage} from './escena.js';
 import {iniciarPorte} from './porte.js';
 const st=new Stage({scale:1,light:1,solar:654});
 let w;
 window.iniciar=(d,n,c)=>{
   if(st.porte){st.porte.liberar();st.porte=null}
   w=new World(d);
   st.draw(w,1/60,false);
   st.porte=iniciarPorte(st,w,n,c);
   return {...st.porte.inspeccion.marcas,duracion:st.porte.duracion};
 };
 window.instante=t=>{
   st.pasoPorte=t;
   st.draw(w,1/60,false);
   return st.renderer.domElement.toDataURL('image/jpeg',.93);
 };
 `},bundle:true,minify:true,legalComments:'inline',loader:{'.jpg':'dataurl'},target:'es2022',write:false});
writeFileSync(process.argv[2],result.outputFiles[0].text);
