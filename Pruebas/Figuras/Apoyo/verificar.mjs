/** Comprobaciones automáticas con las trazas completas. Evita comparar
 * costes de material de pantalla con costes de cálculo de postura. */
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {performance} from 'node:perf_hooks';
import {arte,web,inicial} from '../Oficio/original.mjs';
import {casos,traza,ubicar,redondear as r} from './tramos.mjs';
const entrada=archivo=>JSON.parse(readFileSync(new URL(archivo,import.meta.url)));
const antes=entrada('control.json'),ahora=entrada('resultado.json');
assert.deepEqual(antes.maximo1m,ahora.maximo1m);
assert.deepEqual(antes.maximoPie1m,ahora.maximoPie1m);
const suma=(lista,k)=>lista.reduce((n,a)=>n+a[k],0);
const max=(lista,k)=>Math.max(...lista.map(q=>q.medidas[k]?.max||0));
function fila(datos) {
    const total=Object.values(datos);
    const motor=total.filter(q=>q.tipo!=='eje'&&q.hz===60);
    const libre=total.filter(q=>q.tipo==='eje'&&q.modo==='correr'&&q.hz===60);
    const alcance=['deslizamiento_mm','giroApoyado_grados','derivaEnApoyo_mm','contacto_mm','penetracion_mm','desfaseTobillo_mm','botaEnBota_mm','inversionLateral_mm','extremoLevantado_mm'];
    const movimientos=['velocidadEnFuertePendiente_m_s','deslizamiento_mm','giroApoyado_grados','pie_mm','giroPie_grados','cinturaVertical_mm','despegue_mm','aterrizaje_mm','frenada_mm'];
    const picos=(lista,claves)=>Object.fromEntries(claves.map(k=>[k,max(lista,k)]));
    return {poses:suma(total,'poses'),solapes:suma(total,'solapes'),ambos:suma(total,'ambos'),cruces:suma(total,'cruce'),
        picos:picos(total,alcance),motor60:picos(motor,movimientos),carreraLibre60:picos(libre,movimientos)};
}
for(const [id,tipo,modo,via] of casos)for(const hz of [60,30,15]){
    const k=id+'_'+hz,a=antes.casos[k],b=ahora.casos[k];
    for(const clave of ['tipo','modo','via','vel','meta','poses','hz','paradas'])assert.deepEqual(a[clave],b[clave],k+' / '+clave);
    assert.deepEqual(a.medidas.velocidad_m_s,b.medidas.velocidad_m_s,k);
    assert.deepEqual(a.medidas.pendiente_pct,b.medidas.pendiente_pct,k);
    if(tipo==='eje')assert.equal(b.medidas.velocidad_m_s.max,modo==='andar'?1.65:4.2,k);
    else {
        for(const m of b.meta)if(m.alto){
            assert.equal(m.alto,'Fin del recorrido.',k);
            assert.ok(m.error_m<.111,k);
        }
        const tope=b.medidas.velocidadEnFuertePendiente_m_s.max;
        assert.ok(tope<=(via==='subir'?1.15:1.36),k);
    }
}
const a=fila(antes.casos),b=fila(ahora.casos);
assert.equal(Object.keys(ahora.casos).length,42);
assert.equal(a.poses,b.poses);
for(const k of ['solapes','ambos','cruces'])assert.equal(b[k],0,k);
for(const k of ['deslizamiento_mm','giroApoyado_grados','contacto_mm','derivaEnApoyo_mm','penetracion_mm','desfaseTobillo_mm','inversionLateral_mm'])assert.ok(b.picos[k]<.01,k);
assert.ok(a.motor60.deslizamiento_mm>=200);
assert.ok(b.motor60.giroPie_grados<10);
assert.ok(b.carreraLibre60.giroPie_grados<9);
assert.ok(b.motor60.pie_mm<.55*a.motor60.pie_mm);
assert.ok(b.picos.extremoLevantado_mm<a.picos.extremoLevantado_mm);
function porte(k) {
    return entrada(k).casos.map(({tiempoJS_ms,...medidas})=>medidas);
}
const ensayos=porte('porteActual.json');
assert.deepEqual(ensayos,porte('../porte.json'));
const js=readFileSync(new URL('figuras.js',web),'utf8');
const sha=x=>createHash('sha256').update(x).digest('hex');
const partidas=entrada('porteActual.json').partidas;
assert.deepEqual(partidas,entrada('../porte.json').partidas);
for(const [nombre,hash] of Object.entries(partidas)){
    const texto=readFileSync(new URL('../../Mision/Partidas/'+nombre+'.json',import.meta.url));
    assert.equal(sha(texto),hash,'Partida actualizada, repetir los ensayos de porte');
}
const referencia=inicial(arte),vigente=inicial(js);
const tramos=casos.filter(([id])=>id==='retroceso_andar'||id==='giros_altos_andar').map(q=>traza(q).pasos);
function medir(modelo,divisor,tiempos) {
    for(const pasos of tramos) {
        const actor=modelo.persona('elvira');
        for(let i=0;i<pasos.length;i+=divisor) {
            const q=pasos[i];
            const inicio=performance.now();
            ubicar(actor,q,modelo.sueloVisual);
            const coste=performance.now()-inicio;
            tiempos?.push(coste);
            // Al pausar, el dibujo de la misma pose no puede dar un paso adicional.
            if(i%36===0) {
                const matrices=actor.userData.apoyos.map(p=>p.matrixWorld.toArray());
                ubicar(actor,q,modelo.sueloVisual);
                if(modelo===vigente)assert.deepEqual(matrices,actor.userData.apoyos.map(p=>p.matrixWorld.toArray()));
                assert.ok(actor.position.x===q.p[0]&&actor.position.z===-q.p[1]&&actor.rotation.y===-q.a);
            }
        }
    }
}
function resumir(tiempos) {
    tiempos.sort((a,b)=>a-b);
    const p=f=>r(tiempos[Math.floor(f*tiempos.length)]);
    const superanPresupuesto=tiempos.filter(v=>v>1000/60).length;
    return {n:tiempos.length,mediana:p(.5),p95:p(.95),p99:p(.99),maximo:r(tiempos.at(-1)),
        superanPresupuesto,porcentajeSobre16_67:r(100*superanPresupuesto/tiempos.length)};
}
const coste={};
for(const divisor of [1,2,4]){
   const lista=[['control',referencia],['actual',vigente]],datos={control:[],actual:[]};
   for(let i=0;i<6;i++) {
       for(const [etiqueta,modelo] of lista)medir(modelo,divisor,i?datos[etiqueta]:null);
       lista.reverse();
   }
   coste[60/divisor]=Object.fromEntries(lista.map(([k])=>[k,resumir(datos[k])]));
}
const informe={node:process.version,banco:'Node sobre retroceso y giros altos. Misma geometría, ensamblado y llamada de pose. Cinco tandas alternando el orden tras una de calentamiento. Sin dibujo.',sha256:{control:sha(arte),actual:sha(js)},
    casos:Object.keys(ahora.casos).length,control:a,actual:b,regresionPorte:ensayos.length,partidas,actualizacionJS_ms:coste};
writeFileSync(new URL('./pruebas.json',import.meta.url),JSON.stringify(informe,null,2)+'\n');
console.log(JSON.stringify(informe,null,2));
