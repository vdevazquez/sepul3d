/** Apoyo independiente de las pistas de suelo en la posición del juego. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {places,main} from '../../../PrototipoWeb/geo.js';
import {bordeCells} from '../../../PrototipoWeb/borde.js';
import * as actual from '../../../PrototipoWeb/figuras.js';
import {inicial,arte} from '../Oficio/original.mjs';
const control=inicial(arte);
const z=actual.sueloVisual;
const objetos=[
    ['huellas',places.huellas,.6],['grano',places.grano,1.2],
    ...Array.from({length:24},(_,i)=>{
        const [x,y]=main.at(i*.75);
        return ['rastro'+i,[x,y+Math.sin(i*1.94)*.21],i*1.25];
    })
];
function componentes(n,I) {
    const padre=Array.from({length:n},(_,i)=>i),ids=new Map();
    function grupo(i){return padre[i]===i?i:padre[i]=grupo(padre[i])}
    for(let i=0;i<I.length;i+=3){
        const p=grupo(I[i]);
        padre[grupo(I[i+1])]=p;padre[grupo(I[i+2])]=p;
    }
    const indice=Array(n).fill(-1);
    for(const v of I) {
        const g=grupo(v);
        if(!ids.has(g))ids.set(g,ids.size);
        indice[v]=ids.get(g);
    }
    return {partes:ids.size,indice};
}
function probar(modelo,k,p,a){
    const o=modelo.objeto(k==='huellas'?k:'grano'),[x,y]=p,h=z(p), c=Math.cos(a),s=Math.sin(a);
    const ground=(u,v)=>z([x+c*u-s*v,y-s*u-c*v])-h;
    const m=o.children[0], attr=m.geometry.attributes.position, t=o.position.clone();
    if(modelo===actual)assert.equal(m.geometry.attributes.marca.count,attr.count);
    const ini=attr.array.slice(),I=m.geometry.index.array;
    o.position.set(x,h,-y);o.rotation.order='YXZ';o.rotation.y=-a;
    const inclinar=()=>{
        o.rotation.x=-Math.atan((ground(0,.1)-ground(0,-.1))*5);
        o.rotation.z=Math.atan((ground(.1,0)-ground(-.1,0))*5);
    };
    inclinar();
    o.userData.animate(0,0,0,false,ground);o.updateMatrixWorld(true);
    const salida=attr.array.slice(),e=attr.version;
    for(let i=1;i<=180;i++){
        inclinar();o.userData.animate(i/60,0,0,false,ground);
    }
    o.updateMatrixWorld(true);
    assert.deepEqual(salida,attr.array);
    assert.equal(attr.version,e);
    let muestras=0;
    const medir=v=>{muestras++;return (v.y-z([v.x,-v.z]))*1000};
    const vs=[];
    const {indice,partes}=componentes(attr.count,I);
    const bajos=Array(partes).fill(Infinity);
    for(let j=0;j<attr.count;j++){
        const v=t.clone().fromBufferAttribute(attr,j).applyMatrix4(m.matrixWorld);
        vs.push(v);
        const i=indice[j];
        if(i!==-1)bajos[i]=Math.min(bajos[i],medir(v));
    }
    const inicial=bajos.slice();
    let cruces=0;
    for(let j=0;j<I.length;j+=3){
        const i=indice[I[j]],A=vs[I[j]],B=vs[I[j+1]],C=vs[I[j+2]];
        for(let u=0;u<=5;u++)for(let v=0;v<=5-u;v++){
            t.copy(A).multiplyScalar((5-u-v)*.2).addScaledVector(B,u*.2).addScaledVector(C,v*.2);
            bajos[i]=Math.min(bajos[i],medir(t));
        }
        // En estos dos lugares las caras de suelo son las de la rejilla.
        // Su distancia vertical a la pista es lineal en cada intersección.
        const x0=Math.min(A.x,B.x,C.x),x1=Math.max(A.x,B.x,C.x);
        const z0=Math.min(A.z,B.z,C.z),z1=Math.max(A.z,B.z,C.z);
        for(let c=Math.floor(2*x0);c<=Math.floor(2*x1);c++)
        for(let f=Math.floor(2*z0);f<=Math.floor(2*z1);f++)assert.ok(!bordeCells.has((f+305)*1000+c+305));
        const comprobar=()=>{cruces++;bajos[i]=Math.min(bajos[i],medir(t))};
        for(const [p,q] of [[A,B],[B,C],[C,A]]){
            for(const [u,v] of [[p.x,q.x],[p.z,q.z],[p.x+p.z,q.x+q.z]]){
                const h=Math.ceil(2*Math.min(u,v))*.5;
                if(h>Math.min(u,v)&&h<Math.max(u,v)){
                    t.copy(p).lerp(q,(h-u)/(v-u));
                    comprobar();
                }
            }
        }
        const x=Math.ceil(2*x0)*.5,w=Math.ceil(2*z0)*.5;
        if(x<=x1&&w<=z1){
            const dx=x-A.x,dz=w-A.z,b=B.x-A.x,c=C.x-A.x,k=B.z-A.z,l=C.z-A.z,d=b*l-c*k;
            const u=(dx*l-dz*c)/d,v=(dz*b-dx*k)/d;
            if(u>=0&&v>=0&&u+v<=1){
                t.set(x,A.y*(1-u-v)+B.y*u+C.y*v,w);
                comprobar();
            }
        }
    }
    o.userData.animate(0,0);
    assert.deepEqual(ini,attr.array);
    return {partes,triangulos:I.length/3,vertices:attr.count,muestras,cruces,
        menorHueco_mm:Math.min(...bajos),mayorHueco_mm:Math.max(...bajos),
        componentesSinContacto:bajos.filter(v=>v>.01).length,
        errorDeVertice_mm:Math.max(...inicial.map(Math.abs))};
}
const casos=objetos.map(([k,p,a])=>({id:k,este_m:p[0]+437250,norte_m:p[1]+4572050,rumbo_rad:a,
    antes:probar(control,k,p,a),revision:probar(actual,k,p,a)}));
function total(clave){
    const datos=casos.map(q=>q[clave]);
    const suma=k=>datos.reduce((n,a)=>n+a[k],0);
    return {partes:suma('partes'),triangulos:suma('triangulos'),vertices:suma('vertices'),muestras:suma('muestras'),cruces:suma('cruces'),
        menorHueco_mm:Math.min(...datos.map(v=>v.menorHueco_mm)),mayorHueco_mm:Math.max(...datos.map(v=>v.mayorHueco_mm)),
        componentesSinContacto:suma('componentesSinContacto'),errorDeVertice_mm:Math.max(...datos.map(v=>v.errorDeVertice_mm))};
}
const antes=total('antes'),revision=total('revision');
console.log({antes,revision});
assert.ok(revision.triangulos<1.10*antes.triangulos);
assert.ok(revision.vertices<1.6*antes.vertices);
assert.equal(revision.componentesSinContacto,0);
assert.ok(revision.errorDeVertice_mm<.01);
assert.ok(revision.menorHueco_mm>-.01);
writeFileSync(new URL('pistas.json',import.meta.url),JSON.stringify({crs:'EPSG:25830',descripcion:'Posiciones de la ficción sobre el terreno de la partida. Se mide el hueco mínimo de cada pieza conexa al suelo. Se prueban vértices, cruces con las aristas de la rejilla, nodos interiores y 21 puntos baricéntricos por triángulo, incluidos sus extremos. El valor negativo indica penetración.',antes,revision,casos},null,2)+'\n');
