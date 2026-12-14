/** Prueba independiente de geometría enviada a GPU en la capa óptica.
 * No usa el punto de contacto que computa vuelo.js para colocar la llanta.
 * Toma todas las caras de rodadura, las subdivide y proyecta al suelo visible.
 */
import {writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {sueloVisual} from '../../../PrototipoWeb/figuras.js';
import {height} from '../../../PrototipoWeb/geo.js';
import {flight} from '../../../PrototipoWeb/vuelo.js';
import datos from '../../../Arte/Geometria/objetos_pnoa.json' with {type:'json'};
const requireWeb=createRequire(new URL('../../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three'),V=()=>new T.Vector3(),M=()=>new T.Matrix4();
const escena=new T.Scene(),start=performance.now(),capas=flight(escena);
const duracion=performance.now()-start;
const {coches,copas,conjunto}=capas.capas;
assert.equal(datos.length,15);
assert.equal(conjunto.count,12);
assert.equal(copas.children.length,12);
for(const c of [false,true])for(const a of [false,true]){
    capas(c,a);assert.equal(coches.visible,c);assert.equal(copas.visible,a);
}
escena.updateMatrixWorld(true);
const red=(n,d=4)=>Number(n.toFixed(d)),lim=(a)=>[Math.min(...a),Math.max(...a)].map(n=>red(n));
const informe={malla:'LiDAR 2025 · 0,50 m y parche local de Subida El Salvador',coches:[],copas:[],niveles:[]};
let numMuestras=0;
function comprobar(g){
    const o=datos.find(a=>a.id===g.name);
    assert(o && !o.conflicto);
    assert.equal(g.position.x,o.x);assert.equal(g.position.z,-o.y);
    assert.equal(g.position.y,sueloVisual([o.x,o.y]));
    assert.equal(g.rotation.y,-o.azimut*Math.PI/180);
    return o;
}
for(const g of coches.children.filter(o=>o.isGroup)){
    const o=comprobar(g),angulo=o.azimut*Math.PI/180,c=Math.cos(angulo),s=Math.sin(angulo);
    const anterior_mm=[],contactos_mm=[];
    const m=M(),A=V(),B=V(),C=V(),D=V(),P=V(),Q=V(),v=V(),att=conjunto.geometry.attributes.position;
    for(const i of [-1,1])for(const j of [-1,1]){
        const x=i*(o.ancho*.5-.062),z=j*o.largo*.323;
        anterior_mm.push(red(1000*(height([o.x,o.y])+.007-sueloVisual([o.x+c*x-s*z,o.y-s*x-c*z])),2));
    }
    for(let i=0;i<conjunto.count;i++){
        if(conjunto.userData.apoyos[i].id!==o.id)continue;
        conjunto.getMatrixAt(i,m);m.premultiply(conjunto.matrixWorld);
        let distancia=Infinity;
        for(let k=0;k<32*7*4;k+=4){
            A.fromBufferAttribute(att,k).applyMatrix4(m);B.fromBufferAttribute(att,k+1).applyMatrix4(m);
            C.fromBufferAttribute(att,k+2).applyMatrix4(m);D.fromBufferAttribute(att,k+3).applyMatrix4(m);
            // Exclusión conservadora de la parte superior de la rueda.
            if(Math.min(A.y,B.y,C.y,D.y)>g.position.y+.18)continue;
            for(let u=0;u<=16;u++){
                P.lerpVectors(A,B,u/16);Q.lerpVectors(D,C,u/16);
                for(let w=0;w<=20;w++){
                    v.lerpVectors(P,Q,w/20);
                    distancia=Math.min(distancia,v.y-sueloVisual([v.x,-v.z]));
                    numMuestras++;
                }
            }
        }
        assert(Math.abs(distancia)<.001,'Rueda fuera de plano '+o.id+' '+distancia);
        contactos_mm.push(red(distancia*1000));
    }
    assert.equal(contactos_mm.length,4);
    informe.coches.push({id:o.id,centro:g.userData.centro.map(x=>red(x)),pendientes_pct:g.userData.pendientes.map(x=>red(x*100)),
        ajusteSuspension_mm:g.userData.suspension.map(x=>red(x*1000)),centrosVerticalesPrevios_mm:anterior_mm,
        distanciasMinimasBandas_mm:contactos_mm});
}
informe.muestrasRodadura=numMuestras;
for(const g of copas.children){
    const o=comprobar(g),tronco=g.children[0],lod=g.children[1],v=V(),m=M();
    const raiz_mm=[],niveles=[];
    for(let i=0;i<g.userData.cuello.length;i++){
        v.fromBufferAttribute(tronco.geometry.attributes.position,i).applyMatrix4(tronco.matrixWorld);
        const dif=v.y-sueloVisual([v.x,-v.z]);
        raiz_mm.push(1000*dif);assert(Math.abs(dif+.014)<.00001);
    }
    for(const {object:r,distance:d} of lod.levels){
        const posicion=r.geometry.attributes.position,limites=new T.Box3();
        for(let i=0;i<r.count;i++){
            r.getMatrixAt(i,m);
            for(let j=0;j<posicion.count;j++){
                v.fromBufferAttribute(posicion,j).applyMatrix4(m);
                limites.expandByPoint(v);
            }
        }
        const {min:a,max:b}=limites;
        assert(Math.abs(b.y-g.userData.alto)<.0001);
        assert(Math.max(-a.x,b.x)<o.ancho*.5+.001);
        assert(Math.max(-a.z,b.z)<o.largo*.5+.001);
        niveles.push({distancia_m:d,ramillas:r.count,alturaEnvolvente_m:[red(a.y),red(b.y)],ancho_m:red(b.x-a.x),largo_m:red(b.z-a.z)});
    }
    informe.copas.push({id:o.id,centro:g.userData.centro.map(x=>red(x)),alturaConApoyo:g.userData.apoyo,
        alturaModelo_m:g.userData.alto,raiz_mm:lim(raiz_mm),niveles});
}
const camara=new T.PerspectiveCamera();
for(const [i,d] of [[0,10],[1,35],[2,80]]){
    const dibujo={distanciaPorArbol_m:d,triangulosRamas:0,triangulosRamillas:0,instancias:0,llamadasVegetacion:0};
    for(const g of copas.children){
        const [tronco,lod]=g.children;
        camara.position.copy(g.position);camara.position.z+=d;camara.updateMatrixWorld();
        lod.update(camara);
        assert.equal(lod.getCurrentLevel(),i);
        const visibles=lod.levels.filter(l=>l.object.visible);assert.equal(visibles.length,1);
        const hoja=visibles[0].object;
        dibujo.triangulosRamas+=tronco.geometry.index.count/3;
        dibujo.triangulosRamillas+=hoja.geometry.index.count/3*hoja.count;
        dibujo.instancias+=hoja.count;dibujo.llamadasVegetacion+=2;
    }
    informe.niveles.push(dibujo);
}
informe.llamadasVehiculos=0;informe.triangulosVehiculos=0;
coches.traverseVisible(o=>{if(o.isMesh){informe.llamadasVehiculos++;informe.triangulosVehiculos+=o.geometry.index.count/3*(o.count??1)}});
writeFileSync(new URL('./apoyo.json',import.meta.url),JSON.stringify(informe,null,2)+'\n');
console.log(JSON.stringify({construccion_ms:red(duracion),muestras:numMuestras,coches:informe.coches,niveles:informe.niveles}));
