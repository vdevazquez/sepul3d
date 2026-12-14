/** Prueba adicional de cancelación y colocaciones alternativas de la mula.
 * Se conservan el estado y la posición de Elvira. Estos casos sintéticos
 * comprueban márgenes del gesto y no constituyen partidas completas.
 */
import {createRequire,registerHooks} from 'node:module';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const ruta=k=>new URL(k,import.meta.url),web=k=>ruta('../../PrototipoWeb/'+k);
const modo=process.argv.includes('--sin-obras')?'sinObras':
    process.argv.includes('--desde-guardado')?'desdeGuardado':'directa';
const salidas={directa:'variantesPorte.json',desdeGuardado:'Corral/DesdePlano9.json',sinObras:'Corral/SinObras.json'};
const fuentes=[ruta('variantesPorte.mjs'),...['05_Camino_del_Trigo','06_Ultima_entrega'].map(n=>ruta('../Mision/Partidas/'+n+'.json')),
    ...['motor','figuras','pisadas','porte','cederPaso','apartarMula','geo','continuidad'].map(k=>web(k+'.js')),web('contornos.json')];
const firmar=()=>Object.fromEntries(fuentes.map(u=>[u.pathname.split('/').at(-1),
    createHash('sha256').update(readFileSync(u)).digest('hex')]));
const firmas=firmar();
// Control en otro proceso. El código de los actores y del porte no cambia.
// Se quitan sólo los tres grupos de contornos que se añadieron en el plano 10.
if(modo==='sinObras'){
    const url=web('contornos.json');
    const datos=JSON.parse(readFileSync(url)).filter(q=>!['Margen','Curva','Peana'].includes(q.id));
    registerHooks({load(id,ctx,next){
        if(id===url.href)return {format:'json',source:JSON.stringify(datos),shortCircuit:true};
        return next(id,ctx);
    }});
}
const {World,offset,bearing}=await import(web('motor.js'));
const {persona,personaFila,rumboFila,mula,objeto,sueloVisual}=await import(web('figuras.js'));
const {situar}=await import(web('pisadas.js'));
const {iniciarPorte}=await import(web('porte.js'));
const {PLANO}=await import(web('continuidad.js'));
const {wall,places,dist,nearObstacle}=await import(web('geo.js'));
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
const stage={scene:new T.Scene(),cam:new T.PerspectiveCamera(56,16/9,.052,740),
    nodes:{elvira:persona('elvira'),mula:mula(),corral:objeto('corral'),puesto:objeto('puesto'),fila0:personaFila(0)},cord:[],opt:{gentle:false}};
for(const o of Object.values(stage.nodes))stage.scene.add(o);
const archivo=nombre=>JSON.parse(readFileSync(new URL('../Mision/Partidas/'+nombre+'.json',import.meta.url)));
const ms=n=>+n.toFixed(5);
const casos=[];
function explorar(carga,lado,r,az) {
    const d=archivo(carga?'05_Camino_del_Trigo':'06_Ultima_entrega');
    d.plano=9;
    if(modo==='directa'){
        new World(d);
        assert.equal(d.plano,PLANO);
    }
    const k='S'+lado,clave=carga?'corral':'ines';
    d.s.sacos[k]=carga?'corral':'mula';
    d.s.sacos[lado===1?'S2':'S1']=carga?'corral':'mula';
    d.s.auxilio=r>4.4;
    d.s.ramal=false;
    d.m=offset(places[clave],az*Math.PI/180,r);
    d.ma=bearing(d.m,d.p);
    const w=new World(d),antes=JSON.stringify(d);
    if(wall(d.m,.57,d.lab)||dist(d.p,d.m)<.79||w.solid.some(o=>nearObstacle(d.m,o,.57)))return;
    if(!new World(structuredClone(d)).act(clave,(carga?'cargar':'descargar')+k).ok)return;
    for(const [o,q,a] of [[stage.nodes.puesto,places.puesto,Math.PI],[stage.nodes.corral,places.corral,Math.PI],[stage.nodes.mula,d.m,d.ma]]){
        const c=Math.cos(a),s=Math.sin(a);
        o.position.set(q[0],sueloVisual(q),-q[1]);o.rotation.y=-a;
        const suelo=(x,z)=>sueloVisual([q[0]+c*x-s*z,q[1]-s*x-c*z])-o.position.y;
        o.userData.animate(d.t,0,o===stage.nodes.puesto?w.state.pan:w.state.carga,true,suelo,d.s.sacos);
        o.updateMatrixWorld(true);
    }
    const cliente=stage.nodes.fila0;
    cliente.visible=!!w.state.cola&&dist(w.pos.fila0,d.p)<9;
    if(cliente.visible){
        const q=w.pos.fila0,rumbo=rumboFila(0,q,w.pos.ines);
        cliente.userData.animate(d.t,0,0,false,situar(cliente,q,rumbo));
        cliente.updateMatrixWorld(true);
    }
    const iniciales=stage.scene.children.slice();
    const anterior=Object.values(stage.nodes).map(o=>[o.visible,...o.position.toArray(),...o.rotation.toArray()]);
    const c=iniciarPorte(stage,w,k,carga);
    const {actor,saco,objetivos,margen}=c.inspeccion;
    let muros=0,fuera=0,error=0,maxCam=0;
    const tmp=new T.Vector3(),camara=tmp.clone();
    let retiro=0,muroPrevio=0;
    if(c.preparar>0){
        const instantes=[...Array.from({length:24},(_,i)=>c.preparar*(i/24-1)),...c.inspeccion.marcas.cascos]
            .filter(t=>t<0).sort((a,b)=>a-b);
        for(const t of instantes){
            c.actualizar(t);
            assert(!actor.visible&&!saco.visible);
            const q=stage.nodes.mula.position;
            if(wall([q.x,-q.z],.57,d.lab))muroPrevio++;
            retiro++;
        }
    }
    const fases=[...Array.from({length:36},(_,i)=>i*c.duracion/36),...Object.values(c.inspeccion.marcas).filter(Number.isFinite)].sort((a,b)=>a-b);
    for(let i=0;i<fases.length;i++) {
        const t=fases[i];
        c.actualizar(t);
        const q=actor.position;
        if(wall([q.x,-q.z],.239,d.lab)||wall([stage.cam.position.x,-stage.cam.position.z],.17,d.lab,stage.cam.position.y))muros++;
        for(const v of [saco.position,actor.position,tmp.copy(q).add(new T.Vector3(0,1.64,0))]){
            const p=v.clone().project(stage.cam);
            if(Math.abs(p.x)>1||Math.abs(p.y)>1||p.z<0||p.z>1)fuera++;
        }
        if(i>0)maxCam=Math.max(maxCam,camara.distanceTo(stage.cam.position));
        camara.copy(stage.cam.position);
        if(c.inspeccion.cerrar===1)for(let j=0;j<2;j++)error=Math.max(error,actor.userData.palmas[j].getWorldPosition(tmp).distanceTo(objetivos[j]));
    }
    c.liberar();
    assert.equal(stage.scene.children.length,iniciales.length);
    assert(stage.scene.children.every((o,i)=>o===iniciales[i]));
    assert.deepEqual(Object.values(stage.nodes).map(o=>[o.visible,...o.position.toArray(),...o.rotation.toArray()]),anterior);
    assert.equal(JSON.stringify(w.data),antes);
    casos.push({accion:(carga?'cargar':'descargar')+k,r,az,margen,muros,fuera,retiro,muroPrevio,cesion:!!c.inspeccion.cesion,preparar_s:ms(c.preparar),error_mm:ms(error*1000),duracion_s:ms(c.duracion),maxCam_m:ms(maxCam)});
}
for(const carga of [true,false])for(const lado of [1,2])for(const radio of [1.73,2.4,3.8,5.3])for(let a=0;a<360;a+=30)explorar(carga,lado,radio,a);
const resumen={casos:casos.length,apartados:casos.filter(c=>c.retiro).length,muroPrevio:casos.filter(c=>c.muroPrevio).length,
    cesiones:casos.filter(c=>c.cesion).length,sinRodeo:casos.filter(c=>!c.margen).length,muros:casos.filter(c=>c.muros).length,
    encuadresFallidos:casos.filter(c=>c.fuera).length,fueraAlcance:casos.filter(c=>c.error_mm>5).length,
    maximo_mm:Math.max(...casos.map(c=>c.error_mm)),duracion_s:[Math.min(...casos.map(c=>c.duracion_s)),Math.max(...casos.map(c=>c.duracion_s))]};
assert.deepEqual(firmar(),firmas,'Las fuentes cambiaron durante el ensayo');
writeFileSync(process.env.SALIDA??ruta(salidas[modo]),JSON.stringify({modo,plano:PLANO,firmas,resumen,casos},null,2)+'\n');
console.log(resumen);
