/** Carga A y B con el mismo terreno, usando la adaptación únicamente en memoria.
 * Node 24. Los dos usos de figuras.js tienen direcciones de módulo distintas.
 */
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {adaptarFiguras,restaurarFiguras,firma} from '../../../Arte/Figuras/Movimiento/integrar.mjs';

import {pathToFileURL} from 'node:url';
import {resolve,sep} from 'node:path';

export const webJuego=new URL('../../../PrototipoWeb/',import.meta.url);
export const web=process.env.MOVIMIENTO_WEB?pathToFileURL(resolve(process.env.MOVIMIENTO_WEB)+sep):webJuego;
export const archivo=nombre=>new URL(nombre,web);
const figura=readFileSync(archivo('figuras.js'),'utf8');
const andar=readFileSync(new URL('../../../Arte/Figuras/Movimiento/locomocion.js',import.meta.url),'utf8');
const fuentes=new Map([
    [archivo('figuras.js?antes').href,restaurarFiguras(figura)],
    [archivo('figuras.js?despues').href,adaptarFiguras(figura)],
    [archivo('locomocion.js').href,andar]
]);
export const firmas=Object.fromEntries(Array.from(fuentes,([k,v])=>[k.substring(web.href.length),firma(v)]));
const hooks=registerHooks({
    resolve(nombre,ctx,siguiente) {
        if(nombre==='./locomocion.js'&&fuentes.has(ctx.parentURL)){
            return {url:archivo('locomocion.js').href,shortCircuit:true};
        }
        return siguiente(nombre,ctx);
    },
    load(url,ctx,siguiente) {
        if(fuentes.has(url))return {format:'module',source:fuentes.get(url),shortCircuit:true};
        return siguiente(url,ctx);
    }
});
export const antes=await import(archivo('figuras.js?antes'));
export const despues=await import(archivo('figuras.js?despues'));
export const geo=await import(archivo('geo.js'));
export const T=await import(archivo('node_modules/three/build/three.module.js'));
hooks.deregister();
if(import.meta.main)console.log(firmas);
