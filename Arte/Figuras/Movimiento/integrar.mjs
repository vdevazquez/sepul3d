/** Adaptación reversible de figuras para reproducir las dos tomas.
 * Sólo trabaja con texto en memoria. No modifica ningún archivo del juego.
 */
import {createHash} from 'node:crypto';

export const firmaBase='0b5ea78a0da9df70b027ca3bc926200bf8753b43a1e37cbc98538f690314891c';
export const firmaPropuesta='37175cbb2305e87bc0605f1a12e439873a8ce79a088b0fe7f3c8fa2791d983bb';
export const firma=texto=>createHash('sha256').update(texto).digest('hex');

// La marcha libre se compara también en versiones con un porte distinto.
// Se conserva el mismo gesto de carga en las dos ramas de cada pareja.
export const firmaRecogeA='a7a0a64dde6372c49a22a7ff4e24ddf8553bdead64cc510db6cf5bfef0eb7c4e';
export const firmaRecogeB='0fbdfdaaf097016175c1c62b9508d8c2fcd1e42e2e7288e199ea7d3f1665a872';
function convertir(s,volver) {
    const rueda=[firmaRecogeA,firmaRecogeB].includes(firma(s));
    const destino=rueda?(volver?firmaRecogeA:firmaRecogeB):(volver?firmaBase:firmaPropuesta);
    if(firma(s)===destino)return s;
    function cambia(a,b,n=1) {
        if(volver)[a,b]=[b,a];
        if(s.split(a).length!==n+1)throw Error('El punto de montaje ha cambiado. '+a);
        s=s.replaceAll(a,b);
    }
    cambia("import * as T from 'three';","import * as T from 'three';\nimport {locomocion} from './locomocion.js';");
    cambia("if(vuelo>0) pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeX,-vuelo*.68));","if(vuelo>0&&!orden?.marcha) pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeX,-vuelo*.68));",2);
    cambia("soporte(raiz,q.p.pie,tiempo,vel,suelo,q.x,q.z,q.vuelo,q.yaw,1,1,q);","if(q.colocar)q.colocar();\n    else soporte(raiz,q.p.pie,tiempo,vel,suelo,q.x,q.z,q.vuelo,q.yaw,1,1,q);");
    cambia("let sueloFila,recogerPaso=false;","const marcha=espera?null:locomocion(p,id,t,h,br,ps,falda,alto,ancho,soporte,separarBotas,bordesSuela);\n    let sueloFila,recogerPaso=false;");
    cambia("mirar(tiempo+(f.oficio?.indice??0)*1.72);","mirar(tiempo+(f.oficio?.indice??0)*1.72);\n        if(marcha&&suelo!==plano)return marcha(tiempo,v,ramal,suelo,inicio);");
    cambia('if(arco>8.5*dt){','const limite=orden.marcha?13.5:8.5;\n            if(arco>limite*dt){');
    cambia('const avance=mix(1,8.5*dt/arco,sat((vuelo-.004)/.041));','const avance=mix(1,limite*dt/arco,sat((vuelo-.004)/.041));');
    if(firma(s)!==destino)throw Error('Revisar la versión de figuras.js antes de comparar los resultados');
    return s;
}
export const adaptarFiguras=codigo=>convertir(codigo,false);
export const restaurarFiguras=codigo=>convertir(codigo,true);
