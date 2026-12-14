/** Controles geométricos de distancia conocidos a priori, sin pasos de juego. */
import assert from 'node:assert/strict';
import {feet} from './banco.mjs';
import {medirMalla} from './distancia.mjs';
const a=feet[0][3],b=feet[0][0],c=feet[0][2],centro=[(a[0]+b[0])/2,(a[1]+b[1])/2];
const normal=(a,b)=>{
 const x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y);
 return [y/l,-x/l];
};
const n=normal(a,b),u=normal(c,a),k=Math.hypot(n[0]+u[0],n[1]+u[1]),bisectriz=[(n[0]+u[0])/k,(n[1]+u[1])/k];
function prueba(nombre,p,e,puntos,valor,tipo){
 const xy=puntos.map(([x,y])=>[p[0]+x*e[1]+y*e[0],p[1]-x*e[0]+y*e[1]]);
 const position={count:3,getX:i=>xy[i][0],getY:i=>78,getZ:i=>-xy[i][1]};
 const m={name:nombre,geometry:{attributes:{position}},matrixWorld:{elements:[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]}};
 const r={vertices:0,aristas:0,dentro:0,cruces:0};
 medirMalla(m,r,(clave,v,min,d)=>{if(clave==='malla'){r.valor=v;r.clase=d.punto}});
 assert.ok(Math.abs(r.valor-valor)<1e-8,nombre);
 if(tipo)assert.equal(r.clase,tipo);
 if(tipo==='cruce')assert.ok(!r.dentro&&r.cruces>0);
 console.log(nombre,r.valor,r.clase);
}
prueba('Vértice exterior',centro,n,[[0,.083],[.02,.12],[-.03,.15]],.083,'vértice');
prueba('Vértice interior',centro,n,[[0,-.031],[.02,.05],[-.02,.04]],-.031,'vértice');
prueba('Jamba atravesada',centro,n,[[0,.23],[.02,-1.35],[-.02,-1.35]],0,'cruce');
prueba('Esquina frente al borde',a,bisectriz,[[-.07,.129],[.07,.129],[0,.229]],.129,'arista');
prueba('Proyección degenerada',centro,n,[[0,.1],[0,.1],[0,.1]],.1,'vértice');
