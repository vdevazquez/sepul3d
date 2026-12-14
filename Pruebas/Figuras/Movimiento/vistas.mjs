/** Tres cámaras ortográficas sincronizadas. La figura gira libremente.
 * La tercera vista deja ver cómo cambia el pie de apoyo en la inversión.
 */
import {despues,archivo} from './modelo.mjs';
import {medir} from './medir.mjs';
import {pelicula} from './series.mjs';
import {lamina,pegar} from './raster.mjs';
import {once} from 'node:events';

const {prepararActores}=await import(archivo('actuacion.js'));
const w=480,h=540,W=w*3;
const dibujo=lamina(w,h,Number(process.env.MUESTRAS||2));
const camaras=[
    {yaw:3.00,elevacion:.20,escala:.44,base:.885},
    {yaw:-1.35,elevacion:.18,escala:.44,base:.885},
    {yaw:.26,elevacion:.79,escala:.46,base:.717}
];
const elvira=despues.persona('elvira');
const paso=medir(elvira);
const escena={nodes:{elvira}};
const mundo={data:{p:[0,0],m:null,t:0,s:{ramal:false}},speed:0};
for(const d of pelicula()){
    paso(d);
    mundo.data.t=d.t;
    mundo.data.p=[d.x,d.y];
    mundo.speed=d.v;
    const lienzo=Buffer.alloc(W*h*3);
    const restaurar=prepararActores(escena,mundo,{dialogo:null,segundos:0,reloj:d.t});
    try{
        for(const [j,vista] of camaras.entries())pegar(lienzo,W,dibujo(elvira,vista),j*w,0,w,h);
    }finally{restaurar()}
    if(!process.stdout.write(lienzo))await once(process.stdout,'drain');
}
