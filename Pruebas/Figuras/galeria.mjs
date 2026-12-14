import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {writeFileSync,readFileSync} from 'node:fs';
const path=a=>fileURLToPath(new URL(a,import.meta.url));
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const {buildSync}=requireWeb('esbuild');
const result=buildSync({
  entryPoints:[path('./sala.js')],write:false,bundle:true,format:'iife',
  target:'es2022',minify:true,nodePaths:[path('../../PrototipoWeb/node_modules')],legalComments:'inline'
});
const base=readFileSync(path('./sala.html'),'utf8');
const lic=readFileSync(path('../../PrototipoWeb/THREE-LICENSE.txt'),'utf8');
writeFileSync(path('./Galeria.html'),base.replace('/* programa */',()=>result.outputFiles[0].text.replaceAll('</script','<\\/script')).replace('<!-- licencia -->','<!--\n'+lic+'\n-->'));
