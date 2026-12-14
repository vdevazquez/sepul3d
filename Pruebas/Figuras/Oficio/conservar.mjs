/** Verifica los datos reales del GLB, la reversibilidad del cambio de acabado
 * y la repetición del gesto al pausar y volver al mismo tiempo del juego. */
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {modelos,instanciar,req} from './original.mjs';
import * as actual from '../../../PrototipoWeb/figuras.js';
const T=req('three'),glb={},gestos={},alternancia={};
for(const id of modelos) {
    const b=readFileSync(new URL('../GLB/'+id+'.glb',import.meta.url));
    const largo=b.readUInt32LE(12),j=JSON.parse(b.toString('utf8',20,20+largo));
    const o=instanciar(actual,id),p=j.meshes[0].primitives[0];
    const salto=i=>28+largo+j.bufferViews[j.accessors[i].bufferView].byteOffset;
    const {POSITION,NORMAL,COLOR_0}=p.attributes;
    const x=salto(POSITION),n=salto(NORMAL),c=salto(COLOR_0),f=salto(p.indices);
    let contador=0,cara=0,limite=0;
    o.updateMatrixWorld(true);
    o.traverseVisible(q=>{
       if(!q.isMesh)return;
       const {position,normal,color}=q.geometry.attributes;
       const v=new T.Vector3(),m=new T.Matrix3().getNormalMatrix(q.matrixWorld);
       for(const i of q.geometry.index.array)assert.equal(b.readUInt16LE(f+2*cara++),contador+i);
       for(let i=0;i<position.count;i++,contador++){
          v.fromBufferAttribute(position,i).applyMatrix4(q.matrixWorld);
          for(let k=0;k<3;k++)assert.equal(Math.fround(v.getComponent(k)),b.readFloatLE(x+12*contador+4*k));
          v.fromBufferAttribute(normal,i).applyNormalMatrix(m);
          if(!v.lengthSq())v.set(0,1,0);
          for(let k=0;k<3;k++)assert.equal(Math.fround(v.getComponent(k)),b.readFloatLE(n+12*contador+4*k));
          v.fromBufferAttribute(color,i);
          if(Math.max(v.x,v.y,v.z)>1)limite++;
          v.clampScalar(0,1);
          for(let k=0;k<3;k++)assert.equal(v.getComponent(k),b.readFloatLE(c+16*contador+4*k));
          assert.equal(b.readFloatLE(c+16*contador+12),1);
       }
    });
    assert.equal(contador,j.accessors[POSITION].count);
    assert.equal(cara,j.accessors[p.indices].count);
    glb[id]={vertices:contador,triangulos:cara/3,colorAcotado:limite,sha256:createHash('sha256').update(b).digest('hex')};
}
for(const id of [...modelos,'corral','carro','puesto','cuenta','grano']){
    const o=modelos.includes(id)?instanciar(actual,id):actual.objeto(id);
    const mallas=[];
    o.traverse(q=>{if(q.isMesh)mallas.push([q,!!q.geometry.attributes.hilo,q.material])});
    for(const activo of [true,false,false,true,false,true]){
        actual.detalleFiguras(o,activo);
        for(const [q,conAcabado,anterior] of mallas)assert.equal(q.material===anterior,!conAcabado||activo);
    }
    alternancia[id]={mallas:mallas.length,acabadas:mallas.filter(v=>v[1]).length};
}
for(const id of modelos.slice(0,8)){
    const o=actual.persona(id),h=o.getObjectByName('Cabeza y tocado').geometry.attributes.hilo;
    let cambios=0,maximo=0,repetidos=0;
    for(let i=0;i<=420;i++){
       const t=i/60;
       o.userData.animate(t);
       const antes=h.version;
       let valor=0;
       for(let j=0;j<h.count;j++){
          const k=h.getW(j);
          valor=Math.max(valor,(k-Math.round(k))/.35);
       }
       if(valor>.001)cambios++;
       maximo=Math.max(valor,maximo);
       o.userData.animate(t);
       assert.equal(antes,h.version);
       repetidos++;
    }
    assert.ok(maximo>.999);assert.ok(cambios>=10&&cambios<=34);
    gestos[id]={muestras:421,parcialesOCerrados:cambios,pausas:repetidos};
}
writeFileSync(new URL('./conservacion.json',import.meta.url),JSON.stringify({glb,alternancia,gestos},null,2)+'\n');
console.log('Comparación exacta de',Object.keys(glb).length,'modelos,',Object.keys(alternancia).length,'grupos y',Object.keys(gestos).length,'gestos');
