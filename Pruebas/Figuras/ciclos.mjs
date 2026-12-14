/** Muestreo de la marcha en el sitio. Las matrices están en orden de columnas.
 * Los intervalos se refieren al orden sin soldar del GLB estático de exportar.mjs. */
import {createRequire} from 'node:module';
import {writeFileSync,readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {persona,mula} from '../../PrototipoWeb/figuras.js';
import {recorrerFigura} from './exportar.mjs';
const destino=new URL(process.env.FIGURAS_GLB||'./GLB/',import.meta.url);
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
const redondear=n=>+n.toFixed(7);
const matriz=m=>m.toArray().map(redondear);

// Ajuste por mínimos cuadrados de una matriz afín a la sección de tela deformada.
// Se mantiene la coordenada vertical del punto inicial como variable independiente.
function tela(a,b,k,n) {
    const A=new T.Matrix3().set(0,0,0,0,0,0,0,0,0);
    const B=new T.Matrix3().set(0,0,0,0,0,0,0,0,0);
    for(let i=k;i<k+n;i++) {
        const p=[a.getX(i),a.getZ(i),1],q=[b.getX(i),b.getY(i)-a.getY(i),b.getZ(i)];
        for(let j=0;j<3;j++)for(let r=0;r<3;r++) {
            A.elements[j*3+r]+=p[r]*p[j];
            B.elements[j*3+r]+=q[r]*p[j];
        }
    }
    // En los arcos de dos vértices se regulariza la transformación hacia identidad.
    const eps=1e-10;
    A.elements[0]+=eps;A.elements[4]+=eps;A.elements[8]+=eps;
    B.elements[0]+=eps;B.elements[5]+=eps;
    const e=B.multiply(A.invert()).elements;
    return new T.Matrix4().set(e[0],0,e[3],e[6],e[1],1,e[4],e[7],e[2],0,e[5],e[8],0,0,0,1);
}
function guardar(id,o,velocidad,paso,cuantos) {
    const series=[], partes=[], cuadros=[], anclajes=[];
    let inicio=0;
    o.updateMatrixWorld(true);
    recorrerFigura(o,q=>{
        const pos=q.geometry.attributes.position, cantidad=pos.count;
        if(q.name==='Saya y bajos') {
            assert.equal(cantidad,288);
            const base=pos.clone();
            for(let i=0;i<9;i++){
                // La mezcla entre piernas cambia al cruzar estos límites en X.
                // Separar los cinco arcos evita aplanar los pliegues al andar.
                const lado=k=>Math.abs(base.getX(k))<.5/4.6?0:Math.sign(base.getX(k));
                for(let k=i*32;k<(i+1)*32;){
                    const ini=k,sector=lado(k);
                    while(k<(i+1)*32&&lado(k)===sector)k++;
                    const n=k-ini;
                    partes.push({nombre:q.name+' '+ini,inicio:inicio+ini,cantidad:n,base:matriz(q.matrixWorld)});
                    series.push(()=>q.matrixWorld.clone().multiply(tela(base,pos,ini,n)));
                }
            }
        } else {
            partes.push({nombre:q.name,inicio,cantidad,base:matriz(q.matrixWorld)});
            series.push(()=>q.matrixWorld);
        }
        inicio+=cantidad;
    });
    const glb=readFileSync(new URL(id+'.glb',destino));
    const meta=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
    assert.equal(inicio,meta.accessors[0].count);
    const duracion=paso/velocidad, fps=cuantos/duracion;
    for(let i=0;i<cuantos;i++){
        o.userData.animate(i/fps,velocidad);
        o.updateMatrixWorld(true);
        cuadros.push(series.map(fn=>matriz(fn())));
        anclajes.push(o.userData.agarre.getWorldPosition(o.position.clone()).toArray().map(redondear));
    }
    for(const c of cuadros)for(const m of c)assert.ok(m.every(Number.isFinite));
    const datos={fps,velocidad,duracion,partes,cuadros,anclajes};
    writeFileSync(new URL(id+'.json',destino),JSON.stringify(datos)+'\n');
    console.log(id,partes.length,'partes',cuadros.length,'cuadros',fps,'muestras/s');
}
const participantes=process.argv.slice(2);
for(const [id,v] of Object.entries({elvira:1.65,mula:1.48,vecino:1.13,vecina:1.13,lope:1.45})){
    if(participantes.length&&!participantes.includes(id))continue;
    if(id==='mula')guardar(id,mula(),v,1.6,32);
    else {
        const o=persona(id),talla=o.getObjectByName('Escala de cuerpo').scale.y;
        const paso=talla*(.57+.74*Math.min(1,v/talla/1.53));
        guardar(id,o,v,paso,Math.round(30*paso/v));
    }
}
