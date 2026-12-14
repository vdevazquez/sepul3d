/** Dos copias de la geometría y el movimiento con una sola fuente de
 * posiciones de motor. Se conserva el recorte de El Salvador con la
 * triangulación local del desembarco superior. */
import {fileURLToPath} from 'node:url';
import {writeFileSync,readFileSync} from 'node:fs';
import {web,req,arte} from '../Oficio/original.mjs';
import {casos,traza,ang} from './tramos.mjs';
import {hill} from '../../../PrototipoWeb/geo.js';
import {sueloVisual as z} from '../../../PrototipoWeb/figuras.js';
const carpeta=fileURLToPath(web);
const loc=r=>new URL(r,import.meta.url);
const lector=r=>readFileSync(r,'utf8');
import {diseno} from './optica.mjs';
const vistas=[],trazas={};
for(const [id,nombre,caso,inicio,i,fin,explica] of diseno){
    const t=trazas[caso]??=traza(casos.find(x=>x[0]===caso)).pasos;
    const m=t[i].m;
    vistas.push({id,nombre,caso,inicio,i,fin,explica,rumbo:ang(m)});
}
for(const k of Object.keys(trazas)){
    const fin=Math.max(...vistas.filter(v=>v.caso===k).map(v=>v.fin));
    trazas[k]=trazas[k].slice(0,fin+1);
}
// El rectángulo incluye las posiciones anteriores al primer cuadro visible,
// para conservar el historial de los apoyos y el giro de las piernas.
const x0=-68,y0=47,nx=197,ny=107;
const alturas=new Float32Array(nx*ny);
for(let f=0;f<ny;f++)for(let c=0;c<nx;c++)alturas[f*nx+c]=z([x0+c*.5,y0-f*.5]);
for(const pasos of Object.values(trazas))for(const {p:[x,y]} of pasos){
    if(x<x0+3||x>x0+(nx-1)*.5-3||y<y0-(ny-1)*.5+3||y>y0-3)throw Error('Traza fuera del recorte.');
}
const eje=Array.from({length:Math.ceil(hill.length*16)+1},(_,i)=>hill.at(Math.min(hill.length,i/16)));
const nodos=Array.from(new Uint32Array(alturas.buffer));
const base=Math.min(...nodos);
const datos=`
export const base=${base},x0=${x0},y0=${y0},nx=${nx},ny=${ny};
const nodos=${JSON.stringify(nodos.map(v=>v-base))};
const z=new Float32Array(new Uint32Array(nodos.map(v=>v+base)).buffer);
export function height([x,y]) {
    const c=(x-x0)*2,f=(y0-y)*2;
    return c>=0&&c<nx&&f>=0&&f<ny?z[f*nx+c]:0;
}
export const vistas=${JSON.stringify(vistas)},trazas=${JSON.stringify(trazas)},eje=${JSON.stringify(eje)};`;
const comp=await req('esbuild').build({
 entryPoints:[fileURLToPath(loc('./vista.js'))],nodePaths:[carpeta+'node_modules'],
 plugins:[{name:'apoyo',setup(b){
    b.onResolve({filter:/^figuras-(previas|actuales)$/},x=>({path:x.path,namespace:'actores'}));
    b.onLoad({filter:/.*/,namespace:'actores'},({path})=>({resolveDir:carpeta,loader:'js',
        contents:path==='figuras-previas'?arte:lector(new URL('figuras.js',web))}));
    b.onResolve({filter:/^(\.\/geo\.js|recorte)$/},()=>({path:'recorte',namespace:'suelo'}));
    b.onLoad({filter:/.*/,namespace:'suelo'},()=>({resolveDir:carpeta,loader:'js',contents:datos}));
 }}],
 write:false,bundle:true,format:'iife',target:'es2022',minify:true,legalComments:'inline'
});
const baseHTML=lector(loc('vista.html'));
const licencia=lector(new URL('THREE-LICENSE.txt',web));
writeFileSync(loc('./Comparar.html'),baseHTML.replace('/* programa */',()=>comp.outputFiles[0].text.replaceAll('</script','<\\/script')).replace('<!-- licencia -->','<!--\n'+licencia+'\n-->'));
