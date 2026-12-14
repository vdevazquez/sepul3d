/** Carga la instantánea de control con la misma versión de Three.js y las
 * mismas curvas de nivel que el candidato de producción. */
import {createRequire} from 'node:module';
import {readFileSync,mkdtempSync,unlinkSync,rmdirSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
export const web=new URL('../../../PrototipoWeb/',import.meta.url);
export const req=createRequire(new URL('package.json',web));
export const fuente=readFileSync(new URL('./figurasInicial.js.txt',import.meta.url),'utf8');
if(createHash('sha256').update(fuente).digest('hex')!=='cbfc86383cc2cdb44a28e9dacae3072ed1f21312dece4ba8f16a5cee8491c83e')throw Error('Control de partida incorrecto');
export const modelos=['elvira','ines','domingo','sancha','martin','yusuf','lope','sol','vecino','vecina','mula','oveja1','oveja2','oveja3','saco1','saco2'];
export const instanciar=(A,id)=>id==='mula'?A.mula():id.startsWith('oveja')||id.startsWith('saco')?A.objeto(id):A.persona(id);
export const arte=readFileSync(new URL('../Apoyo/figurasPrevias.js.txt',import.meta.url),'utf8');
if(createHash('sha256').update(arte).digest('hex')!=='5ad9dc1a3e1b5ba8eb7044fe774432cd93ace039630d5eed83c45ef9f909f92a')throw Error('Control de indumentaria incorrecto');
export function inicial(codigo=fuente){
    const tmp=mkdtempSync(join(tmpdir(),'sepulveda-oficio-')),file=join(tmp,'original.cjs');
    try{
        req('esbuild').buildSync({bundle:true,format:'cjs',platform:'node',outfile:file,
            stdin:{resolveDir:fileURLToPath(web),contents:codigo}});
        return req(file);
    }finally{
        try{unlinkSync(file)}catch{}
        rmdirSync(tmp);
    }
}
