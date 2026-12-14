// Solo para la prueba de paridad con la limitación aprobada de la marcha manual.
import { readFileSync,writeFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
import { limitarCarrera } from '../../Arte/Subida/Planeamiento/limite_experimental.mjs';
import m from '../../Arte/Subida/medicion_desembarco.json' with {type:'json'};
import C from '../../PrototipoWeb/control.json' with {type:'json'};

const U=m.direccion_ascendente,V=m.normal_positiva;
const tabla=new URL('./lateral.txt',import.meta.url);
const lineas=['# este_m norte_m rumbo_rad objetivo_cm_s limite_cm_s'];
for (const s of [77.48,77.56,77.68,77.89,80.8,84.25,87.33,87.65,87.82,87.87])
for (const e of [.8,1.119,1.121,1.55,1.91,2.14,2.201])
for (const grados of [0,32,45,58,90,180,224,270])
for (const v of [1.65,4.2]){
  const p=m.extremo.map((v,i)=>v+(s-m.longitud_eje_m)*U[i]+e*V[i]);
  const dir=Math.atan2(U[0],U[1])+grados*Math.PI/180;
  const r=limitarCarrera(p,dir,v,C);
  lineas.push([...p,dir,v*100,r*100].map(n=>n.toFixed(12)).join(" "));
}
const salida=lineas.join('\n')+'\n';
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(tabla,'utf8').replaceAll('\r\n','\n'),salida);
else writeFileSync(tabla,salida);
console.log('   Franja lateral de El Salvador · '+(lineas.length-1)+' controles JS de velocidad y orientación.');
