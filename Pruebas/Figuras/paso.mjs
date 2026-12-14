/** Comparación de la trayectoria de pies, cascos y cintura en cada cuadro.
 * Usar después de apoyos.mjs. Simulación sin render ni colisión del personaje.
 */
import {writeFileSync} from 'node:fs';
import {persona,mula,sueloVisual as altura} from '../../PrototipoWeb/figuras.js';
import {path,barbacana,hill,main} from '../../PrototipoWeb/geo.js';
import C from '../../PrototipoWeb/control.json' with {type:'json'};
const hz=60;
const ms=n=>+n.toFixed(5);
function estadistica(lista) {
    lista.sort((a,b)=>a[0]-b[0]);
    const q=f=>ms(lista[Math.floor(lista.length*f)][0]);
    const [max,t]=lista.at(-1);
    return {n:lista.length,p95:q(.95),p99:q(.99),maximo:ms(max),segundoMaximo:ms(t)};
}
function trayectoria(actor,ruta,vel) {
    const o=actor==='mula'?mula():persona(actor);
    const cintura=o.getObjectByName(actor==='mula'?'Lomo, cinchas, aparejo y esquila':'Jubón, manto y cinto');
    const muestras=Array.from(o.userData.apoyos,p=>({p,pos:null,previo:null}));
    const vector=o.position.clone(),pie=[],acel=[],vertical=[],pelvis=[],despegues=[];
    let yAnt,velAnt;
    for(let i=0;i<Math.floor(hz*ruta.length/vel);i++){
        const t=i/hz,s=t*vel,[x,y]=ruta.at(s),h=altura([x,y]);
        const ant=ruta.at(s-.27),sig=ruta.at(s+.27);
        const a=Math.atan2(sig[0]-ant[0],sig[1]-ant[1]), sa=Math.sin(a), ca=Math.cos(a);
        o.position.set(x,h,-y);o.rotation.y=-a;
        o.userData.animate(t,vel,actor==='mula'?2:0,actor==='mula',(u,w)=>altura([x+ca*u-sa*w,y-sa*u-ca*w])-h);
        o.updateMatrixWorld(true);
        const yy=cintura.getWorldPosition(vector).y;
        if(i>0) {
            const v=yy-yAnt;
            vertical.push([Math.abs(v)*1e3,t]);
            if(i>1)pelvis.push([Math.abs(velAnt-v)*1e3,t]);
            velAnt=v;
        }
        yAnt=yy;
        for(const m of muestras){
            const q=m.p.getWorldPosition(vector);
            if(m.pos) {
                const d=q.clone().sub(m.pos);
                pie.push([1000*d.length(),t]);
                if(m.previo)acel.push([1000*d.distanceTo(m.previo),t]);
                m.previo=d;
                m.pos.copy(q);
            } else m.pos=q.clone();
            if(m.p.userData.cambioForzado)despegues.push({t:ms(t),metro:ms(s)});
        }
    }
    return {m_s:vel,despegues,desplazamientoPie_mm:estadistica(pie),segundaDiferenciaPie_mm:estadistica(acel),
        desplazamientoVerticalCintura_mm:estadistica(vertical),segundaDiferenciaVerticalCintura_mm:estadistica(pelvis)};
}
const calle=path(barbacana), bajar=path(hill.points.slice().reverse());
const casos={
    barbacanaPie:trayectoria('elvira',calle,C.andar),
    barbacanaCarrera:trayectoria('elvira',calle,C.correr),
    barbacanaMula:trayectoria('mula',calle,C.cargada),
    subidaElSalvador:trayectoria('elvira',hill,C.subir),
    bajadaElSalvador:trayectoria('elvira',bajar,C.bajar),
    trigoAzogue:trayectoria('elvira',main,C.andar)
};
writeFileSync(new URL('./continuidad.json',import.meta.url),JSON.stringify({hz,casos},null,2)+'\n');
for(const [id,q] of Object.entries(casos)) console.log(id,q.despegues.length,...Object.values(q).slice(2).map(r=>[r.maximo,r.segundoMaximo]));
