import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {persona,mula} from '../../PrototipoWeb/figuras.js';
const T=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url))('three');
const leer=n=>readFileSync(new URL('./GLB/'+n,import.meta.url));
const estadistica=a=>{
    a.sort((x,y)=>x-y);
    return {n:a.length,p95:+a[Math.floor(a.length*.95)].toFixed(6),maximo:+a.at(-1).toFixed(6)};
};
const datos={};
for(const id of ['elvira','mula','vecino','vecina','lope']) {
    const b=leer(id+'.glb'),{partes,cuadros,velocidad,fps}=JSON.parse(leer(id+'.json'));
    const largo=b.readUInt32LE(12),glb=JSON.parse(b.toString('utf8',20,20+largo));
    const o=id==='mula'?mula():persona(id);
    const A=new T.Vector3(),B=new T.Vector3(),M=new T.Matrix4(),I=new T.Matrix4();
    const tela=[],rigidos=[];
    let n=0;
    for(const p of partes){assert.equal(p.inicio,n);n+=p.cantidad}
    assert.equal(n,glb.accessors[0].count);
    for(let i=0;i<cuadros.length;i++){
        o.userData.animate(i/fps,velocidad);
        o.updateMatrixWorld(true);
        const referencia=[];
        o.traverseVisible(q=>{
            if(!q.isMesh)return;
            const xyz=q.geometry.attributes.position;
            for(let j=0;j<xyz.count;j++) referencia.push(new T.Vector3().fromBufferAttribute(xyz,j).applyMatrix4(q.matrixWorld));
        });
        assert.equal(referencia.length,n);
        for(let j=0;j<partes.length;j++){
            const {nombre,inicio,cantidad,base}=partes[j];
            M.fromArray(cuadros[i][j]).multiply(I.fromArray(base).invert());
            for(let k=inicio;k<inicio+cantidad;k++){
                const offset=28+largo+k*12;
                A.set(b.readFloatLE(offset),b.readFloatLE(offset+4),b.readFloatLE(offset+8)).applyMatrix4(M);
                const d=A.distanceTo(referencia[k])*1000;
                (nombre.startsWith('Saya')?tela:rigidos).push(d);
            }
        }
    }
    datos[id]={cuadros:cuadros.length,partes:partes.length,vertices:n,errorRigido_mm:estadistica(rigidos)};
    if(tela.length)datos[id].errorSaya_mm=estadistica(tela);
    assert.ok(datos[id].errorRigido_mm.maximo<.001);
    if(tela.length)assert.ok(datos[id].errorSaya_mm.maximo<.001);
}
console.log(datos);
writeFileSync(new URL('./comparacion_ciclos.json',import.meta.url),JSON.stringify(datos,null,2)+'\n');
