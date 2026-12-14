/** Control de continuidad del rumbo al tomar el ramal, a 60 Hz. */
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const leer=k=>JSON.parse(readFileSync(new URL(k,import.meta.url)));
const a=leer('tomaPrevia.json'),b=leer('retomar.json');
assert.equal(a.casos.length,8);assert.equal(b.casos.length,8);
for(const [k,v] of Object.entries(a.firmas))if(k!=='motor')assert.equal(v,b.firmas[k],k);
const cifras=(q)=>({
 cuadro:q.i,accion:q.accion,aceptada:q.ok,distancia:q.d,
 giro:q.secuencia[0].giro,oreja:q.secuencia[0].oreja,punta:q.secuencia[0].punta,
 maxGiro:Math.max(...q.secuencia.map(z=>z.giro)),maxOreja:Math.max(...q.secuencia.map(z=>z.oreja)),
 maxPunta:Math.max(...q.secuencia.map(z=>z.punta))
});
const casos=a.casos.map((x,k)=>{
 const y=b.casos[k];
 for(const c of ['sentido','retomar','gentle','hz','muestras','atado'])assert.equal(x[c],y[c]);
 assert.equal(x.acciones.length,y.acciones.length);
 const acciones=x.acciones.map((q,j)=>{
  const t=y.acciones[j];
  for(const z of ['ok','texto','accion','i'])assert.equal(q[z],t[z]);
  assert.ok(t.ok);
  return {antes:cifras(q),ahora:cifras(t)};
 });
 return {sentido:y.sentido,retomar:y.retomar,gentle:y.gentle,acciones,
  mismaTrayectoria:x.trayectoria===y.trayectoria,deslizamientos:y.cascos.deslizamientos,deriva:y.cascos.deriva,
  maxSaltoCasco:[x.cascos.traslacion,y.cascos.traslacion],maxGiro:[x.cambioRumbo,y.cambioRumbo],sinRamal:y.ocultaAtada};
});
console.table(casos.map(r=>[r.sentido,r.gentle,r.mismaTrayectoria,r.deslizamientos,r.maxGiro[0],r.maxGiro[1],r.maxSaltoCasco[0],r.maxSaltoCasco[1],r.sinRamal]));
writeFileSync(new URL('oreja.json',import.meta.url),JSON.stringify({antes:a.firmas,despues:b.firmas,
 nota:'Los giros están en grados y las distancias en metros. Se conservan el pivote y el vértice más alto de la primera oreja. Se comprueba el SHA-256 de las posiciones de ambos personajes en cada paso.',
 casos},null,2)+'\n');
for(const c of casos){
 assert.equal(c.mismaTrayectoria,true);
 assert.equal(c.deslizamientos+c.sinRamal,0);
 const toma=c.acciones.find(x=>x.ahora.cuadro===55);
 if(toma){
  assert.ok(toma.ahora.punta<toma.antes.punta&&toma.ahora.punta<.071);
  assert.ok(toma.ahora.giro<toma.antes.giro);
 }
 assert.ok(c.deriva<.00001);
 assert.ok(c.maxGiro[1]<2.771);
}
