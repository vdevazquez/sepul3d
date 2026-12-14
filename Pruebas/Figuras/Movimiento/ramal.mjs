/** Reutiliza el banco del Azogue con las mallas, la cámara y el ramal
 * de la integración que se está comprobando. No invoca el dibujado WebGL.
 */
import {readFileSync,writeFileSync,mkdtempSync,unlinkSync,rmdirSync} from 'node:fs';
import {resolve,join,sep} from 'node:path';
import {pathToFileURL} from 'node:url';
import {registerHooks} from 'node:module';
import {tmpdir} from 'node:os';
import {firma} from '../../../Arte/Figuras/Movimiento/integrar.mjs';

const web=process.env.MOVIMIENTO_WEB?pathToFileURL(resolve(process.env.MOVIMIENTO_WEB)+sep)
    :new URL('../../../PrototipoWeb/',import.meta.url);
const banco=new URL('../Apoyo/Ramal/banco.mjs',import.meta.url);
const carpeta=mkdtempSync(join(tmpdir(),'sepulveda-ramal-'));
const salida=process.env.SALIDA;
const hooks=registerHooks({load(url,ctx,siguiente){
    if(url!==banco.href)return siguiente(url,ctx);
    const source=readFileSync(banco,'utf8').replace(
        "new URL('../../../../PrototipoWeb/',import.meta.url)",
        'new URL('+JSON.stringify(web.href)+')'
    );
    return {format:'module',source,shortCircuit:true};
}});
const informe={};
process.env.BREVE='1';
try{
    for(const modo of ['retomar','cruce']){
        const archivo=join(carpeta,modo+'.json');
        process.env.SALIDA=archivo;
        await import(new URL('../Apoyo/Ramal/'+modo+'.mjs',import.meta.url));
        const {firmas,casos,node,three}=JSON.parse(readFileSync(archivo,'utf8'));
        unlinkSync(archivo);
        Object.assign(informe,{node,three,firmas});
        informe[modo]=casos.map(c=>({
            sentido:c.sentido,retomar:c.retomar,carga:c.carga,muestras:c.muestras,
            visibles:c.ramal,acciones:c.acciones?.map(x=>x.ok),trayectoria:c.trayectoria,
            errorMano:c.mano,errorAnilla:c.anilla,errorUnion:c.union,
            deslizamientos:c.botas.deslizamientos,deriva:c.botas.deriva
        }));
    }
    for(const k of ['locomocion.js','actuacion.js','vestuario.js','viraje.js']){
        informe.firmas[k]=firma(readFileSync(new URL(k,web)));
    }
}finally{
    hooks.deregister();
    if(salida===undefined)delete process.env.SALIDA;
    else process.env.SALIDA=salida;
}
rmdirSync(carpeta);
const resultado=JSON.stringify(informe,null,2)+'\n';
if(salida)writeFileSync(salida,resultado);
else console.log(resultado);
