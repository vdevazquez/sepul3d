/** Toma ortográfica en tiempo real de las dos figuras de calle.
 * La misma ropa y los mismos controles a ambos lados. El ensayo fuerza la
 * prioridad total de la locomoción sobre cualquier gesto de conversación.
 */
import {antes,despues,archivo} from './modelo.mjs';
import {medir} from './medir.mjs';
import {pelicula} from './series.mjs';
import {lamina,pegar} from './raster.mjs';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
const {vestuario}=existsSync(archivo('vestuario.js'))?await import(archivo('vestuario.js')):{};
const w=480,h=540,W=w*2,H=h;
const dibujo=lamina(w,h,Number(process.env.MUESTRAS||2));
const actores=[antes,despues].map(modelo=>{
    const o=modelo.persona('elvira');
    return {o,paso:medir(o),ropa:vestuario?.(o)};
});
const secuencia=pelicula();
for(const [i,d] of secuencia.entries()){
    const lienzo=Buffer.alloc(W*H*3);
    const vista={yaw:i<540?1.31:.32,elevacion:.20,escala:.44,base:.885};
    for(const [j,{o,paso,ropa}] of actores.entries()){
        paso(d);
        ropa?.presentar({t:d.t,velocidad:d.v,marcha:1});
        try{pegar(lienzo,W,dibujo(o,vista),j*w,0,w,h)}
        finally{ropa?.restaurar()}
    }
    if(!process.stdout.write(lienzo))await once(process.stdout,'drain');
}
