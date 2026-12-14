/** Contraste independiente con las caras dibujadas en el visor. Los rayos
 * usan la malla de inspección y las sondas cubren el interior de la suela. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {req} from '../Oficio/original.mjs';
import {persona,sueloVisual as z} from '../../../PrototipoWeb/figuras.js';
import {bordeCells,bordeZ} from '../../../PrototipoWeb/borde.js';
import {casos,traza,ubicar,redondear as red} from './tramos.mjs';
import {recorte} from '../recorte.mjs';
const T=req('three');
const x0=-64,y0=44,n=27;
const g=recorte(T,x0,y0,n,n,z);
const placa=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));
placa.updateMatrixWorld(true);
const celdas=[];
for(const i of bordeCells){
   const x=(i%1000-305)*.5,y=(305-Math.floor(i/1000))*.5;
   if(x>=x0&&y<=y0&&x<x0+(n-1)*.5&&y>y0-(n-1)*.5)celdas.push([x,y]);
}
assert.ok(celdas.length>0);
const rayo=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
const destino=rayo.ray.origin;
let rayos=0,maxError=0;
function comprobar(x,y){
    destino.set(x,150,-y);
    const cruces=rayo.intersectObject(placa,false);
    assert.ok(cruces.length,'Hueco de la malla en '+x+', '+y);
    const distancia=Math.abs(cruces[0].point.y-z([x,y]));
    rayos++;maxError=Math.max(maxError,distancia);
}
for(const [x,y] of celdas)for(let f=0;f<6;f++)for(let c=0;c<6;c++)comprobar(x+(c+.343)/12,y-(f+.612)/12);
let semilla=1300;
function azar(){semilla=(16807*semilla)%2147483647;return semilla/2147483647}
const adyacentes=1200;
for(let i=0;i<adyacentes;i++)comprobar(-62+azar()*8,35+azar()*8);
assert.ok(maxError<1e-6);
const punto=new T.Vector3(),zapata=new T.Vector3();
const registros=[];
for(const id of ['retroceso_andar','giros_altos_andar','bajar_correr','eje_arriba_correr','eje_abajo_correr']){
    const actor=persona('elvira');
    const pasos=traza(casos.find(x=>x[0]===id)).pasos;
    const g=actor.userData.apoyos[0].geometry.attributes.position;
    const suela=[];
    for(let i=0;i<12;i++){
        const a=new T.Vector3().fromBufferAttribute(g,i),b=new T.Vector3().fromBufferAttribute(g,(i+1)%12);
        assert.ok(Math.abs(a.y)<.000001);
        for(let j=0;j<4;j++)for(let k=1;k<=5;k++){
            suela.push(a.clone().lerp(b,j*.25).lerp(new T.Vector3(0,0,-.046),1-.2*k));
        }
    }
    let poses=0,apoyos=0,sondas=0,interiores=0,bajo=0,alto=0;
    for(const q of pasos){
        ubicar(actor,q,z);
        if(q.m<87.5)continue;
        poses++;
        for(const p of actor.userData.apoyos){
            const apoyo=p.userData.vuelo<=1e-6;
            p.getWorldPosition(zapata);
            if(apoyo&&bordeZ(zapata.x,-zapata.z)!==undefined)apoyos++;
            for(const q of suela){
                punto.copy(q).applyMatrix4(p.matrixWorld);
                const h=bordeZ(punto.x,-punto.z);
                const d=punto.y-(h??z([punto.x,-punto.z]));
                sondas++;
                if(h!==undefined)interiores++;
                bajo=Math.max(bajo,-d);
                if(apoyo)alto=Math.max(alto,d);
            }
        }
    }
    assert.ok(poses>20&&interiores>10000&&bajo<.00001);
    registros.push({id,poses,apoyosEnPieza:apoyos,sondas,interiores,penetracionMaxima_mm:red(bajo*1000),extremoMaximo_mm:red(alto*1000)});
}
const suma=k=>registros.reduce((n,t)=>n+t[k],0);
const resumen={celdasLocales:celdas.length,rayos,adyacentes,maxError_mm:red(maxError*1000),sondas:suma('sondas'),
    muestrasEnPieza:suma('interiores'),muestrasDeApoyoEnPieza:suma('apoyosEnPieza'),registros};
writeFileSync(new URL('./aristas.json',import.meta.url),JSON.stringify(resumen,null,2)+'\n');
console.log(resumen);
