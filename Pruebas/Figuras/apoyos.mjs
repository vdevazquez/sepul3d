/** Prueba del aparejo cinemático, separada de colisiones e interacción. Node >= 22. */
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
import {writeFileSync} from 'node:fs';
import {persona,mula,objeto,sueloVisual as height} from '../../PrototipoWeb/figuras.js';
import {height as mdt,original,path,barbacana,hill,main} from '../../PrototipoWeb/geo.js';
import {bordeCells} from '../../PrototipoWeb/borde.js';
import C from '../../PrototipoWeb/control.json' with {type:'json'};

const hz=60, ms=n=>+n.toFixed(5);
function estadistica(lista) {
    if(!lista.length) return null;
    lista.sort((a,b)=>a-b);
    const valor=f=>ms(lista[Math.min(lista.length-1,Math.floor(lista.length*f))]);
    return {n:lista.length,mediana:valor(.5),p95:valor(.95),p99:valor(.99),maximo:valor(1)};
}
// Contraste independiente con los índices de Three.js y una intersección vertical.
// Incluye las cuatro regiones exteriores con sus filas y columnas de 5 m.
function verificarRelieve(){
    const trozos=[[0,299,0,119],[0,299,180,299],[0,119,119,180],[180,299,119,180],[119,180,119,180]];
    const A=new T.Vector3(),B=new T.Vector3(),C=new T.Vector3(),D=new T.Vector3();
    const ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0));
    const errores=[],diferencia=[],contrasteMDT05=[];
    let descartados=0;
    for(const [x0,x1,y0,y1] of trozos) {
        const centro=x0===119&&y0===119, sub=centro?10:1,w=(x1-x0)*sub,h=(y1-y0)*sub;
        const geo=new T.PlaneGeometry(5*(x1-x0),5*(y1-y0),w,h);
        const pos=geo.attributes.position;
        for(let i=0;i<pos.count;i++) {
            const x=x0*5-747.5+(i%(w+1))*5/sub,y=747.5-y0*5-Math.floor(i/(w+1))*5/sub;
            pos.setXYZ(i,x,mdt([x,y]),-y);
        }
        for(let i=0,aceptados=0;aceptados<2000;i++){
            const cx=(i*.6180339887499+.011)%1*w,cy=(i*.14159265358+.033)%1*h;
            // Las celdas trianguladas por separado se comprueban en otros ensayos.
            if(centro && bordeCells.has(1000*Math.floor(cy)+Math.floor(cx))) {
                descartados++;
                continue;
            }
            aceptados++;
            const x=x0*5-747.5+cx*5/sub,y=747.5-y0*5-cy*5/sub;
            ray.origin.set(x,2000,-y);
            const celda=6*(Math.floor(cy)*w+Math.floor(cx));
            let hit;
            for(let t=0;t<=3;t+=3){
                const k=celda+t;
                A.fromBufferAttribute(pos,geo.index.getX(k));
                B.fromBufferAttribute(pos,geo.index.getX(k+1));
                C.fromBufferAttribute(pos,geo.index.getX(k+2));
                hit=ray.intersectTriangle(A,B,C,false,D);
                if(hit)break;
            }
            assert.ok(hit);
            errores.push(Math.abs(D.y-height([x,y]))*1000);
            if(centro) {diferencia.push(Math.abs(D.y-mdt([x,y]))*1000);contrasteMDT05.push(Math.abs(D.y-original([x,y]))*1000);}
        }
        geo.dispose();
    }
    const verificacion={rayosMalla_mm:estadistica(errores),diferenciaConsultaAlturaCentro_mm:estadistica(diferencia),diferenciaMDT05Centro_mm:estadistica(contrasteMDT05),
        bordeBarbacana:{celdasExcluidas:bordeCells.size,rayosDescartadosYRepuestos:descartados,
            alcance:'La comprobación de la rejilla regular excluye las celdas trianguladas por separado. El ensayo de marcha sí consulta los triángulos locales cuando la huella coincide con una de estas celdas.'}};
    assert.ok(verificacion.rayosMalla_mm.maximo<.001);
    return verificacion;
}

function ficha(o) {
    let n=0,tri=0,min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
    o.updateMatrixWorld(true);
    o.traverseVisible(obj=>{
        if(!obj.geometry)return;
        n++;
        const g=obj.geometry;tri+=g.index.count/3;
        for(const v of Object.values(g.attributes)) assert.ok(v.array.every(Number.isFinite));
        const xyz=g.attributes.position;
        const v=o.position.clone();
        for(let i=0;i<xyz.count;i++){
            v.fromBufferAttribute(xyz,i).applyMatrix4(obj.matrixWorld);
            for(let j=0;j<3;j++){
                min[j]=Math.min(min[j],v.getComponent(j));
                max[j]=Math.max(max[j],v.getComponent(j));
            }
        }
    });
    return {mallas:n,triangulos:tri,anchoAltoFondo_m:max.map((v,j)=>ms(v-min[j])),minY:ms(min[1])};
}

function colocar(o,recorrido,metros,t,v,carga,ramal) {
    const [x,y]=recorrido.at(metros), h=height([x,y]);
    const ant=recorrido.at(metros-.27),sig=recorrido.at(metros+.27);
    const a=Math.atan2(sig[0]-ant[0],sig[1]-ant[1]), sa=Math.sin(a), ca=Math.cos(a);
    o.position.set(x,h,-y);o.rotation.y=-a;
    const suelo=(u,w)=>height([x+ca*u-sa*w,y-sa*u-ca*w])-h;
    o.userData.animate(t,v,carga,ramal,suelo);
    o.updateMatrixWorld(true);
}
function trayecto(id,recorrido,v,carga=0,ramal=false) {
    const o=id==='mula'?mula():persona(id);
    const contactos=o.userData.apoyos;
    const lista=contactos.map(p=>{
        const a=p.geometry.attributes.position;
        const suela=[];
        for(let j=0;j<a.count;j++)if(Math.abs(a.getY(j))<1e-6)suela.push(j);
        assert.ok(suela.length>=6);
        const interior=p.name==='Zapato'?[-.135,-.092,-.045,.045]:[];
        const independientes=[];
        for(let i=0;i<suela.length;i++) {
            const u=new T.Vector3().fromBufferAttribute(a,suela[i]),v=new T.Vector3().fromBufferAttribute(a,suela[(i+1)%suela.length]);
            for(const f of [.25,.5,.75]) independientes.push(u.clone().lerp(v,f),u.clone().multiplyScalar(f));
        }
        return {p,a,suela,ant:null,talon:null,interior,independientes};
    });
    const paso=[],perdida=[],error=[],vértice=[],punta=[], elevaciones=[],separaciones=[],v3=o.position.clone();
    const ciclos= Math.floor(hz*recorrido.length/v);
    let cortes=0,plantas=0; const instantes=[],ajustes=[],auxiliares=[];
    for(let i=0;i<=ciclos;i++){
        const t=i/hz;
        colocar(o,recorrido,v*t,t,v,carga,ramal);
        for(const q of lista) {
            const {p,a,suela}=q;
            const xyz=p.getWorldPosition(v3);
            const contacto=xyz.y-height([xyz.x,-xyz.z]);
            if(p.userData.soltarGiro)ajustes.push({t:ms(t),metro:ms(v*t)});
            if(!p.userData.plantado) {
                if(q.ant&&p.userData.cambioForzado) {cortes++;instantes.push({t:ms(t),metro:ms(v*t)});}
                q.ant=null;q.talon=null;
                continue;
            }
            if(q.ant) {
                paso.push(xyz.distanceTo(q.ant)*1000);
                perdida.push(xyz.distanceTo(q.inicio)*1000);
                q.ant.copy(xyz);
            } else {
                plantas++;
                q.inicio=xyz.clone();q.ant=xyz.clone();
            }
            error.push(Math.abs(contacto)*1000);
            let maxErr=0,maxHueco=0,minimo=Math.abs(contacto);
            for(const k of suela){
                v3.fromBufferAttribute(a,k).applyMatrix4(p.matrixWorld);
                if(k===suela[0]){
                    if(q.talon)punta.push(v3.distanceTo(q.talon)*1000);
                    else q.talon=v3.clone();
                }
                const d=height([v3.x,-v3.z])-v3.y;
                minimo=Math.min(minimo,Math.abs(d)); maxErr=Math.max(maxErr,d);maxHueco=Math.max(maxHueco,-d);
            }
            for(const z of q.interior) {
                v3.set(0,0,z).applyMatrix4(p.matrixWorld);
                const d=height([v3.x,-v3.z])-v3.y;
                minimo=Math.min(minimo,Math.abs(d)); maxErr=Math.max(maxErr,d);maxHueco=Math.max(maxHueco,-d);
            }
            if(p.userData.testigoMundo) {
                const [x,y,z]=p.userData.testigoMundo;
                const planoLocal=p.worldToLocal(v3.set(x,y,z));
                assert.ok(Math.abs(planoLocal.y)<1e-6);
                minimo=Math.min(minimo,Math.abs(y-height([x,-z])));
            }
            let errAux=0;
            for(const testigo of q.independientes) {
                v3.copy(testigo).applyMatrix4(p.matrixWorld);
                errAux=Math.max(errAux,height([v3.x,-v3.z])-v3.y);
            }
            auxiliares.push(errAux*1000);
            separaciones.push(minimo*1000);vértice.push(maxErr*1000);elevaciones.push(maxHueco*1000);
        }
    }
    const informe={id,metros:ms(recorrido.length),m_s:v,cuadros:ciclos+1,carga,ramal,plantas,cortes,instantes,ajustes,
        alturaCentroSobreMalla_mm:estadistica(error),penetracionTestigosAdicionales_mm:estadistica(auxiliares),separacionApoyo_mm:estadistica(separaciones),
        derivaCentroDesdeContacto_mm:estadistica(perdida),
        derivaCentroPorCuadro_mm:estadistica(paso),
        derivaVerticeDesdeContacto_mm:estadistica(punta),
        penetracionMaximaSuelaPorCuadro_mm:estadistica(vértice),
        huecoMaximoSuelaPorCuadro_mm:estadistica(elevaciones)};
    assert.ok(plantas>20);
    assert.ok(informe.derivaCentroDesdeContacto_mm.maximo<.01);
    assert.ok(informe.separacionApoyo_mm.maximo<.01);
    assert.ok(informe.penetracionMaximaSuelaPorCuadro_mm.maximo<.01);
    assert.ok(informe.penetracionTestigosAdicionales_mm.maximo<.01);
    return informe;
}

const relieve=verificarRelieve();
const pieza=Object.fromEntries(['elvira','ines','domingo','sancha','martin','yusuf','lope','sol','vecino','vecina'].map(id=>[id,ficha(persona(id))]));
const bestia=mula();pieza.mula=ficha(bestia);
bestia.userData.animate(0,0,2);pieza.mulaCargada=ficha(bestia);
for(const id of ['carro','cuenta','corral','oveja1','oveja2','oveja3','grano','huellas','puesto','saco','pan','molino','horno']) pieza[id]=ficha(objeto(id));
const puesto=objeto('puesto'), carro=objeto('corral');
for(const n of [0,2,3,4,5,8,12,14]){
    puesto.userData.animate(0,0,n);
    assert.equal(puesto.children.filter(o=>o.name.startsWith('Hogaza')&&o.visible).length,n);
}
for(const n of [0,1,2]) {
    for(const o of [carro,bestia]){
        o.userData.animate(.75,1.3,n,true);
        const visibles=[];
        o.traverseVisible(a=>{if(a.name.startsWith('Saco '))visibles.push(a.userData.id)});
        assert.deepEqual(visibles,n===0?[]:n===1?[1]:[1,2]);
    }
}
const ubicaciones=['corral','mula','horno'];
for(const S1 of ubicaciones)for(const S2 of ubicaciones) {
    for(const [sitio,o] of [['corral',carro],['mula',bestia]]) {
        const esperados=[S1,S2].flatMap((a,i)=>a===sitio?[i+1]:[]);
        o.userData.animate(1,0,esperados.length,true,()=>0,{S1,S2});
        const visibles=[];
        o.traverseVisible(a=>{if(a.name.startsWith('Saco '))visibles.push(a.userData.id)});
        assert.deepEqual(visibles,esperados);
    }
}
const caminante=persona('elvira');
for(let i=0;i<240;i++) {
    for(const o of [caminante,bestia]){
        colocar(o,main,16+i/60+(o===bestia?-2:0),i/60,1,2,true);
        const destino=o.userData.agarre;
        const punto=destino.getWorldPosition(o.position.clone());
        assert.ok(punto.toArray().every(Number.isFinite));
        const borde=destino.parent.worldToLocal(punto);
        assert.ok(borde.distanceTo(destino.position)<1e-10);
    }
}
const calle=path(barbacana), bajada=path([...hill.points].reverse());
const casos={
    barbacanaPie:trayecto('elvira',calle,C.andar),
    barbacanaCarrera:trayecto('elvira',calle,C.correr),
    barbacanaRamal:trayecto('elvira',calle,C.ramal,0,true),
    barbacanaMula:trayecto('mula',calle,C.cargada,2,true),
    subidaElSalvador:trayecto('elvira',hill,C.subir),
    bajadaElSalvador:trayecto('elvira',bajada,C.bajar),
    trigoAzogue:trayecto('elvira',main,C.andar)
};
writeFileSync(new URL('./medidas.json',import.meta.url),JSON.stringify({
    hz,metodo:'Avance a velocidad constante por los ejes OSM sobre la rejilla triangulada de 0,50 m de la superficie combinada PNOA LiDAR 2025 y MDT05. No simula la respuesta de las colisiones. Medición geométrica sin render.',
    stock:[0,2,3,4,5,8,12,14],sacos:[0,1,2],distribucionesS1S2:9,anclajesRamal:240,relieve,pieza,casos},null,2)+'\n');
for(const [id,r] of Object.entries(casos)) console.log(id,r.plantas,r.cortes,r.derivaCentroDesdeContacto_mm.maximo,r.derivaVerticeDesdeContacto_mm.maximo,r.penetracionMaximaSuelaPorCuadro_mm.maximo,r.huecoMaximoSuelaPorCuadro_mm.maximo);
