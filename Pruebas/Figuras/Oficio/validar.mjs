/** Comprueba a nivel binario la cinemática, los anclajes y los apoyos.
 * No basta una coincidencia aproximada de las dimensiones finales. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {inicial,arte,modelos,instanciar,req} from './original.mjs';
const actual=inicial(arte);
const T=req('three'),control=inicial();
const vector=(...v)=>new T.Vector3(...v);
const sha=()=>createHash('sha256');
const bytes=b=>Buffer.from(b.buffer,b.byteOffset,b.byteLength);
const escribir=(h,b)=>h.update(bytes(b));
const matriz=(h,m)=>escribir(h,new Float64Array(m.elements));
const suelo=(x,z)=>.074*x-.167*z+.048*Math.tanh(-13*(z+.29));
const frames=157;
const pruebas={};
function uno(id,modulo){
    const o=instanciar(modulo,id);
    const posicion=sha(),jerarquia=sha(),anclajes=sha(),atributos=sha(),indices=sha();
    let vertices=0,triangulos=0,segmentos=0,hilos=0,sinNormal=0;
    o.traverseVisible(q=>{
        if(!q.isMesh)return;
        segmentos++;
        const {attributes:a,index}=q.geometry;
        vertices+=a.position.count;
        triangulos+=index.count/3;
        escribir(indices,index.array);
        for(const v of [a.normal,a.color]){
            assert.ok(v.array.every(Number.isFinite));
            escribir(atributos,v.array);
        }
        if(modulo===actual){
            assert.equal(a.hilo.count,a.position.count);
            assert.ok(a.hilo.array.every(Number.isFinite));
            hilos+=a.hilo.array.byteLength;
            for(const i of new Set(index.array)){
                const d=Math.hypot(a.normal.getX(i),a.normal.getY(i),a.normal.getZ(i));
                if(Math.abs(d-1)>.0001)sinNormal++;
            }
        }
    });
    for(let i=0;i<frames;i++) {
        const t=i/60;
        const peso=i<25?0:i<54?1:i<97?2:1;
        const donde={S1:peso===2||peso===1&&i<54?'mula':'corral',S2:peso===2||peso===1&&i>=97?'mula':'corral'};
        const v=1.6+Math.sin(3*t)*1.12;
        o.userData.animate(t,v,peso,i>12,suelo,donde);
        if(id==='elvira'&&i>=126) {
            const a=(i-126)/30;
            const y=1.126+.23*Math.sin(a*Math.PI);
            o.userData.porte({tiempo:t,suelo,huellas:[[-.129,.109,0,0],[.122,-.012,0,0]],
                objetivos:[vector(-.201,y,-.421),vector(.201,y,-.421)],cerrar:a,
                flexion:.027,inclina:.182,vaiven:.01*Math.cos(2*t),mirada:-.419});
        }
        o.updateMatrixWorld(true);
        o.traverse(q=>{
            jerarquia.update(q.name+(q.visible?'1':'0'));
            matriz(jerarquia,q.matrixWorld);
            if(q.geometry)escribir(posicion,q.geometry.attributes.position.array);
        });
        if(o.userData.agarre)matriz(anclajes,o.userData.agarre.matrixWorld);
        for(const q of o.userData.apoyos??[])matriz(anclajes,q.matrixWorld);
    }
    const geometria={vertices,triangulos,segmentos};
    for(const [k,h] of Object.entries({posicion,jerarquia,anclajes,indices}))geometria[k]=h.digest('hex');
    return {geometria,acabado:atributos.digest('hex'),hilos,sinNormal};
}
for(const id of modelos) {
    const A=uno(id,control),B=uno(id,actual);
    assert.deepEqual(A.geometria,B.geometria,id);
    assert.notEqual(A.acabado,B.acabado,id);
    const {vertices,triangulos,segmentos}=B.geometria;
    pruebas[id]={...B.geometria,normalColorAnterior:A.acabado,normalColorActual:B.acabado,
        verticesSinNormal:B.sinNormal,bytesHilo:B.hilos};
    console.log(id,vertices,triangulos,segmentos,B.sinNormal);
}
const sumar=k=>Object.values(pruebas).reduce((a,r)=>a+r[k],0);
const totales={};
for(const clave of ['vertices','triangulos','segmentos','verticesSinNormal','bytesHilo'])totales[clave]=sumar(clave);
console.log(totales);
writeFileSync(new URL('./invariantes.json',import.meta.url),JSON.stringify({
  three:T.REVISION,posesPorModelo:frames,posesExaminadas:frames*modelos.length,igualdadExacta:true,totales,modelos:pruebas
},null,2)+'\n');
