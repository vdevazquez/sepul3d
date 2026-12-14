/** Movimiento simulado por World sobre el trazado real, con colisiones y mandos
 * automáticos de ensayo. No representa una medición de rendimiento. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {persona,sueloVisual as altura} from '../../PrototipoWeb/figuras.js';
import {main,hill,dist} from '../../PrototipoWeb/geo.js';
import {World,bearing,C} from '../../PrototipoWeb/motor.js';
const hz=60, ms=n=>+n.toFixed(5);
function estadistica(lista) {
    lista.sort((a,b)=>a[0]-b[0]);
    const q=f=>ms(lista[Math.floor(lista.length*f)][0]);
    const [max,t]=lista.at(-1);
    return {n:lista.length,p95:q(.95),p99:q(.99),maximo:ms(max),segundoMaximo:ms(t)};
}
function simular(ruta,signo,vel,lab,divisor) {
    const w=new World(),d=w.data;
    const ini=signo===1?0:ruta.length, fin=signo===1?ruta.length:0;
    d.p=ruta.at(ini);d.a=d.yaw=bearing(d.p,ruta.at(ini+signo*.44));d.lab=lab;
    d.entry=-1;
    w.startWalk(ruta,signo,vel);
    const o=persona('elvira');
    const cintura=o.getObjectByName('Jubón, manto y cinto');
    const plantas=Array.from(o.userData.apoyos,p=>({p,pos:null,previo:null}));
    const vector=o.position.clone(),pie=[],acel=[],vertical=[],pelvis=[],despegues=[],giros=[],deriva=[];
    let yAnt,velAnt,inicioEspera,cuadros=0;
    for(let i=0;i<180*hz;i++) {
        w.step(1/hz);
        if(!w.follow&&inicioEspera===undefined)inicioEspera=i;
        if(inicioEspera!==undefined&&i-inicioEspera>hz)break;
        if(i%divisor)continue;
        cuadros++;
        const t=d.t,[x,y]=d.p,h=altura([x,y]),sa=Math.sin(d.a), ca=Math.cos(d.a);
        o.position.set(x,h,-y);o.rotation.y=-d.a;
        o.userData.animate(t,w.speed,0,false,(u,z)=>altura([x+ca*u-sa*z,y-sa*u-ca*z])-h);
        o.updateMatrixWorld(true);
        const yy=cintura.getWorldPosition(vector).y;
        if(cuadros>1) {
            const v=yy-yAnt;
            vertical.push([Math.abs(v)*1e3,t]);
            if(cuadros>2)pelvis.push([Math.abs(velAnt-v)*1e3,t]);
            velAnt=v;
        }
        yAnt=yy;
        for(const m of plantas){
            const q=m.p.getWorldPosition(vector);
            if(m.pos) {
                const delta=q.clone().sub(m.pos);
                pie.push([1000*delta.length(),t]);
                if(m.previo)acel.push([1000*delta.distanceTo(m.previo),t]);
                m.previo=delta;
                m.pos.copy(q);
            } else m.pos=q.clone();
            if(m.p.userData.plantado) {
                if(m.huella)deriva.push([1000*m.huella.distanceTo(q),t]);
                else m.huella=q.clone();
            } else m.huella=null;
            if(m.p.userData.cambioForzado)despegues.push(ms(t));
            if(m.p.userData.soltarGiro)giros.push(ms(t));
        }
    }
    const error=dist(d.p,ruta.at(fin));
    assert.ok(deriva.length>100);
    return {m_s:vel,lab,divisor,hz_animacion:hz/divisor,cuadros,segundos:ms(d.t),distanciaFinal_m:ms(error),despegues,giros,
       derivaEnApoyo_mm:estadistica(deriva),desplazamientoPie_mm:estadistica(pie),segundaDiferenciaPie_mm:estadistica(acel),
       desplazamientoVerticalCintura_mm:estadistica(vertical),segundaDiferenciaVerticalCintura_mm:estadistica(pelvis)};
}
const casos={};
for(const divisor of [1,2,4]) {
    for(const [id,ruta,signo,vel,lab] of [['subida',hill,1,C.subir,false],['bajada',hill,-1,C.bajar,false],['recorridoLaboratorio',main,1,C.andar,true]]){
        const nombre=id+'_'+hz/divisor,r=casos[nombre]=simular(ruta,signo,vel,lab,divisor);
        console.log(nombre,r.distanciaFinal_m,r.despegues.length,r.giros.length,r.derivaEnApoyo_mm.maximo,r.desplazamientoPie_mm.maximo,r.desplazamientoVerticalCintura_mm.maximo);
    }
}
writeFileSync(new URL('./recorrido.json',import.meta.url),JSON.stringify({hz,casos},null,2)+'\n');
