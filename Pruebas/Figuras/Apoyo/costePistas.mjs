/** Tiempo de colocación del rastro completo, con y sin cambio de rasante. */
import {readFileSync,writeFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import {inicial,arte,web} from '../Oficio/original.mjs';
import {redondear as r} from './tramos.mjs';
const perfiles=JSON.parse(readFileSync(new URL('pistas.json',import.meta.url))).casos;
const versiones=[
    ['antes',inicial(arte)],
    ['revision',inicial(readFileSync(new URL('figuras.js',web),'utf8'))]
];
function crear(modelo){
    const suelo=modelo.sueloVisual;
    return perfiles.map(({id,este_m,norte_m,rumbo_rad:a})=>{
        const x=este_m-437250,y=norte_m-4572050,h=suelo([x,y]),s=Math.sin(a),c=Math.cos(a);
        const actor=modelo.objeto(id==='huellas'?id:'grano');
        const puntos=actor.children[0].geometry.attributes.position;
        const terreno=(u,v)=>suelo([x+c*u-s*v,y-s*u-c*v])-h;
        return {actor,puntos,x,y,h,a,terreno};
    });
}
function colocar(lotes,antes){
    const inicio=performance.now();
    for(const {actor,x,y,h,a,terreno} of lotes){
        actor.position.set(x,h,-y);actor.rotation.y=-a;
        if(antes){
            actor.rotation.order='YXZ';
            actor.rotation.x=-Math.atan((terreno(0,.1)-terreno(0,-.1))*5);
            actor.rotation.z=Math.atan((terreno(.1,0)-terreno(-.1,0))*5);
        }
        actor.userData.animate(1,0,0,false,terreno);
        actor.updateMatrixWorld(true);
    }
    return performance.now()-inicio;
}
function medidas(d){
    d.sort((a,b)=>a-b);
    const p=f=>r(d[Math.floor(f*d.length)]);
    return {n:d.length,mediana:p(.5),p95:p(.95),p99:p(.99),maximo:r(d.at(-1)),porcentajeSobre16_67:r(100*d.filter(x=>x>1000/60).length/d.length)};
}
const datos={antes:{inicio:[],reposo:[]},revision:{inicio:[],reposo:[]}};
for(let i=0;i<42;i++){
    for(const [id,modelo] of versiones){
        const lotes=crear(modelo),antes=id==='antes';
        const coste=colocar(lotes,antes);
        if(i>1)datos[id].inicio.push(coste);
        for(let j=0;j<20;j++){
            const t=colocar(lotes,antes);
            if(i>1)datos[id].reposo.push(t);
        }
    }
    versiones.reverse();
}
for(const v of Object.values(datos))for(const k of Object.keys(v))v[k]=medidas(v[k]);
console.log(datos);
const resumen={node:process.version,lotes:perfiles.length,metodo:'Se alternan las versiones, con dos pasadas de calentamiento. Tiempo de JavaScript en milisegundos para colocar todas las pistas y actualizar matrices. La preparación de la geometría y el dibujo quedan fuera. El reposo repite la colocación sin cambiar los apoyos.',datos};
writeFileSync(new URL('costePistas.json',import.meta.url),JSON.stringify(resumen,null,2)+'\n');
