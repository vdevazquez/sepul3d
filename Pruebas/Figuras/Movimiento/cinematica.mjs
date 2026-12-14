/** Exporta las articulaciones de la marcha recta con los nombres que usa
 * referencias.py. Los pies y las manos se miden en tobillo y muñeca.
 * El eje Y es la vertical, las distancias están en metros.
 */
import {antes,despues,T} from './modelo.mjs';
import {medir} from './medir.mjs';
import {paseo} from './series.mjs';

function serie(modelo,velocidad){
    const o=modelo.persona('elvira');
    const paso=medir(o);
    const cuerpo=o.getObjectByName('Escala de cuerpo');
    const cabeza=o.getObjectByName('Cabeza y tocado');
    const brazos=[];
    o.traverse(p=>{if(p.name==='Antebrazo y mano')brazos.push(p)});
    const m={hz:60,t:[],head:[],root:[]};
    const punto=new T.Vector3();
    const recopilar=(k,p)=>(m[k]??=[]).push(p.toArray());
    for(const [i,d] of paseo(velocidad).entries()){
        const {pies}=paso(d);
        if(i<150)continue;
        m.t.push(d.t);
        recopilar('root',o.position);
        recopilar('head',cabeza.getWorldPosition(punto));
        for(const [k,p] of pies.entries()){
            const s=k?'r':'l';
            recopilar(s+'hipjoint',punto.copy(p.c).applyMatrix4(cuerpo.matrixWorld));
            recopilar(s+'femur',p.rodilla);
            recopilar(s+'tibia',punto.copy(p.t).applyMatrix4(cuerpo.matrixWorld));
            recopilar(s+'clavicle',brazos[k].parent.getWorldPosition(punto));
            recopilar(s+'humerus',brazos[k].getWorldPosition(punto));
            recopilar(s+'radius',punto.set(0,-.243,0).applyMatrix4(brazos[k].matrixWorld));
        }
    }
    return m;
}
const muestras={};
for(const [k,modelo] of Object.entries({antes,despues})){
    for(const v of [1.4,1.65,2.5,3.5,4.2])muestras[k+'_'+v]=serie(modelo,v);
}
process.stdout.write(JSON.stringify(muestras));
