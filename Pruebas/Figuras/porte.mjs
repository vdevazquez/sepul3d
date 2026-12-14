/** Reproducción del porte en las posiciones de las partidas jugables 05 y 06.
 * No modifica las partidas ni el motor. Funciona con Node 22 o superior.
 */
import {createRequire} from 'node:module';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {performance} from 'node:perf_hooks';
import assert from 'node:assert/strict';
import {World,bearing} from '../../PrototipoWeb/motor.js';
import {situar} from '../../PrototipoWeb/pisadas.js';
import {persona,personaFila,rumboFila,mula,objeto,sueloVisual} from '../../PrototipoWeb/figuras.js';
import {iniciarPorte} from '../../PrototipoWeb/porte.js';
import {cameraRay,wall,places,dist} from '../../PrototipoWeb/geo.js';
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),pt=v=>[v.x,-v.z];
const partidas={};
function archivo(nombre){
    const texto=readFileSync(new URL('../Mision/Partidas/'+nombre+'.json',import.meta.url));
    const sha=createHash('sha256').update(texto).digest('hex');
    if(partidas[nombre])assert.equal(partidas[nombre],sha,'La partida cambió durante el ensayo');
    partidas[nombre]=sha;
    return JSON.parse(texto);
}
const hz=60, ms=n=>+n.toFixed(5);
const casos=[],actualizaciones=[];
function crear(aspect){
    const scene=new T.Scene(),cam=new T.PerspectiveCamera(56,aspect,.052,740);
    const nodes={elvira:persona('elvira'),mula:mula(),corral:objeto('corral'),puesto:objeto('puesto')};
    for(const o of Object.values(nodes))scene.add(o);
    return {scene,cam,nodes,cord:[],opt:{gentle:aspect<1}};
}
function prueba(cargar,n,aspect,ambos){
    const d=archivo(cargar?'05_Camino_del_Trigo':'06_Ultima_entrega');
    const k='S'+n,otro=n===1?'S2':'S1';
    d.s.sacos[k]=cargar?'corral':'mula';
    d.s.sacos[otro]=ambos?(cargar?'mula':'horno'):(cargar?'corral':'mula');
    const world=new World(d),stage=crear(aspect),cam=stage.cam,antes=JSON.stringify(d);
    // La fila de Stage lleva el atuendo, el rumbo y el paso lateral de cada
    // cliente. Las referencias a sus mallas siguen el gesto durante el porte.
    const personas=[];
    function presente(id,o,q,a){
        if(dist(q,d.p)>9)return;
        stage.nodes[id]=o;
        stage.scene.add(o);
        const suelo=situar(o,q,a);
        o.userData.animate(d.t,0,0,false,suelo);
        o.updateMatrixWorld(true);
        o.traverseVisible(obj=>{if(obj.isMesh)personas.push(obj)});
    }
    for(let i=0;i<world.state.cola;i++){
        const id='fila'+i,q=world.pos[id];
        presente(id,personaFila(i),q,rumboFila(i,q,world.pos[i?'fila'+(i-1):'ines']));
    }
    for(const id of world.state.activos){
        const q=world.pos[id];
        presente(id,persona(id),q,dist(q,d.p)<3.6?bearing(q,d.p):id==='lope'?1.55:Math.PI);
    }
    const iniciales=stage.scene.children.slice();
    // Partir de la colocación de Stage, con el puesto girado 180 grados.
    for(const [o,q,a] of [[stage.nodes.puesto,places.puesto,Math.PI],[stage.nodes.corral,places.corral,Math.PI],[stage.nodes.mula,d.m,d.ma]]){
        const c=Math.cos(a),s=Math.sin(a);
        o.position.set(q[0],sueloVisual(q),-q[1]);o.rotation.y=-a;
        const terreno=(x,z)=>sueloVisual([q[0]+c*x-s*z,q[1]-s*x-c*z])-o.position.y;
        o.userData.animate(d.t,0,o===stage.nodes.puesto?world.state.pan:world.state.carga,true,terreno,d.s.sacos);
        o.updateMatrixWorld(true);
    }
    const orientaciones=Object.values(stage.nodes).map(o=>o.rotation.toArray());
    const originalA=(cargar?stage.nodes.corral:stage.nodes.mula).getObjectByName('Saco '+n);
    const originalB=(cargar?stage.nodes.mula:stage.nodes.puesto).getObjectByName('Saco '+n);
    const t0=performance.now(),p=iniciarPorte(stage,world,k,cargar);
    const demora=performance.now()-t0;
    const {actor,saco,objetivos,marcas,ruta,margen}=p.inspeccion;
    assert.ok(marcas.pisadas.length>3&&marcas.pisadas.every((t,i,lista)=>t>marcas.salida&&t<=marcas.llegada+.00001&&(!i||t>lista[i-1])));
    let u=0,v=0,rayos=0,muro=0,salto=0,saltoCamara=0,alcance=0,contacto=0,sinAlcance=0,patina=0,penetracion=0,desplazamiento=0,inicio,fin;
    const muestras=[],piel=[],apoyo=[null,null];
    const ray=new T.Raycaster();
    const bloqueos={saco:0,cara:0,palmas:0,rayos:0},impedimentos={};
    const cuerpo=actor.getObjectByName('Cabeza y tocado');
    const maxAlcance=[];
    const tmp=V(),prev=V(),ant=V();
    for(let i=0;i<=Math.ceil(hz*p.duracion);i++){
        const t=Math.min(p.duracion,i/hz),a=performance.now();
        p.actualizar(t);
        muestras.push(performance.now()-a);
        const b=saco.getWorldPosition(V());
        if(!i)inicio=b.distanceTo(originalA.getWorldPosition(V()));
        if(t===p.duracion)fin=b.distanceTo(originalB.getWorldPosition(V()));
        if(!i||t===p.duracion) {
            const referencia=!i?originalA:originalB;
            referencia.updateWorldMatrix(true,false);
            assert.ok(saco.matrixWorld.elements.every((a,j)=>Math.abs(a-referencia.matrixWorld.elements[j])<1e-6));
        }
        if(i>0) {
            salto=Math.max(salto,prev.distanceTo(b));
            saltoCamara=Math.max(saltoCamara,ant.distanceTo(cam.position));
            desplazamiento+=prev.distanceTo(b);
        }
        prev.copy(b);ant.copy(cam.position);
        if(p.inspeccion.cerrar>.999999) {
            for(let j=0;j<2;j++) {
                const objetivo=objetivos[j],distancia=actor.userData.palmas[j].getWorldPosition(tmp).distanceTo(objetivo);
                if(distancia>alcance+1e-6)maxAlcance.push([ms(t),ms(distancia*1000),j]);
                alcance=Math.max(alcance,distancia);
                contacto++;
                if(distancia>.005)sinAlcance++;
                if(i%4===0){
                    const mano=actor.userData.palmas[j],direccion=V(1,0,0).applyQuaternion(actor.quaternion).multiplyScalar(j===0?1:-1);
                    const centro=mano.getWorldPosition(V());
                    ray.set(centro,direccion);
                    const bolsa=ray.intersectObject(saco,false)[0];
                    ray.set(centro.clone().addScaledVector(direccion,.082),direccion.clone().negate());
                    const pielExterior=ray.intersectObject(mano.parent,false)[0];
                    if(pielExterior&&bolsa)piel.push((pielExterior.distance+bolsa.distance-.082)*1000);
                }
            }
        }
        if(i%8===0) {
            const superficies=personas.slice();
            for(const o of [stage.nodes.mula,stage.nodes[cargar?'corral':'puesto']]) {
                o.updateMatrixWorld(true);
                o.traverseVisible(obj=>{if(obj.isMesh)superficies.push(obj)});
            }
            const testigo=(punto,nombre)=>{
                const delta=punto.clone().sub(cam.position),limite=delta.length();
                ray.set(cam.position,delta.normalize());
                const impacto=ray.intersectObjects(superficies,false)[0];
                if(impacto&&impacto.distance<limite-.095) {
                    bloqueos[nombre]++;
                    if(nombre==='saco'&&process.env.DETALLE)console.log('saco oculto',k,t,impacto.object.name,impacto.object.parent.name);
                    const nombrePieza=impacto.object.name;
                    impedimentos[nombrePieza]=(impedimentos[nombrePieza]||0)+1;
                }
            };
            testigo(b.clone().add(V(0,.236)),'saco');
            testigo(cuerpo.getWorldPosition(V()),'cara');
            for(const palma of actor.userData.palmas)testigo(palma.getWorldPosition(V()),'palmas');
            bloqueos.rayos+=4;
        }
        for(const [j,z] of actor.userData.apoyos.entries()){
            const q=z.getWorldPosition(V());
            if(!z.userData.plantado){apoyo[j]=null;continue}
            if(apoyo[j])patina=Math.max(patina,q.distanceTo(apoyo[j]));
            else apoyo[j]=q;
            const xyz=z.geometry.attributes.position;
            for(let a=0;a<xyz.count;a++)if(Math.abs(xyz.getY(a))<1e-6){
                tmp.fromBufferAttribute(xyz,a).applyMatrix4(z.matrixWorld);
                penetracion=Math.max(penetracion,sueloVisual(pt(tmp))-tmp.y);
            }
        }
        if(wall(pt(actor.position),.258,d.lab)||wall(pt(cam.position),.18,d.lab,cam.position.y))muro++;
        for(const q of [actor.position.clone().add(V(0,1.67)),actor.position,b,b.clone().add(V(0,.565)),...objetivos]) {
            if(cameraRay(pt(q),q.y+.22,pt(cam.position),cam.position.y,d.lab,world.fixed.slice(4))<.999)rayos++;
            const n=q.clone().project(cam);
            u=Math.max(u,Math.abs(n.x));v=Math.max(v,Math.abs(n.y));
        }
        assert(!originalA.visible&&!originalB.visible&&saco.visible);
        assert.equal(saco.userData.id,n);
        assert.ok(actor.visible&&stage.nodes.mula.visible&&stage.nodes[cargar?'corral':'puesto'].visible);
        assert.ok(!stage.nodes.elvira.visible);
        assert.equal(stage.nodes.mula.getObjectByName('Saco '+otro[1]).visible,d.s.sacos[otro]==='mula');
        const soporte=cargar?'corral':'puesto';
        assert.equal(stage.nodes[soporte].getObjectByName('Saco '+otro[1]).visible,d.s.sacos[otro]===(cargar?'corral':'horno'));
    }
    assert.equal(JSON.stringify(d),antes);
    piel.sort((a,b)=>a-b);
    p.liberar();p.liberar();
    assert.deepEqual(Object.values(stage.nodes).map(o=>o.rotation.toArray()),orientaciones);
    assert.equal(stage.scene.children.length,iniciales.length);
    assert(stage.scene.children.every((o,i)=>o===iniciales[i]));
    assert.equal(JSON.stringify(d),antes);
    const golpe=world.act(cargar?'corral':'ines',(cargar?'cargar':'descargar')+k);
    assert.ok(golpe.ok,golpe.texto);
    assert.equal(world.data.s.sacos[k],cargar?'mula':'horno');
    assert.equal(world.data.s.sacos[otro],JSON.parse(antes).s.sacos[otro]);
    assert.ok(margen>0&&contacto>400&&alcance<.005);
    assert.ok(patina<.00001&&penetracion<.00001);
    assert.ok(u<1&&v<1&&rayos===0&&muro===0);
    assert.ok(piel.length>100&&piel[0]>-4&&piel.at(-1)<.25);
    if(aspect>1)assert.equal(bloqueos.saco,0);
    actualizaciones.push(...muestras);
    muestras.sort((a,b)=>a-b);
    const est=f=>ms(muestras[Math.floor(muestras.length*f)]);
    const caso={accion:(cargar?'cargar':'descargar')+k,anchoAlto:ms(aspect),auxiliar:JSON.parse(antes).s.sacos[otro],
        origen:JSON.parse(antes).m,rumbo:ms(d.ma),duracion_s:ms(p.duracion),muestras:muestras.length,margen,ruta,
        contactoPalmas:contacto,puntosFuera5mm:sinAlcance,errorPalmas_mm:ms(alcance*1000),pico:maxAlcance.at(-1),
        contactoMalla_mm:{n:piel.length,min:ms(piel[0]),mediana:ms(piel[ Math.floor(piel.length*.5)]),max:ms(piel.at(-1))},
        bloqueos,impedimentos,cesion:!!p.inspeccion.cesion,preparar_s:ms(p.preparar??0),
        errorOrigen_mm:ms(inicio*1000),errorDestino_mm:ms(fin*1000),sacoRecorrido_m:ms(desplazamiento),saltoSaco_mm:ms(salto*1000),
        maxDerivaPie_mm:ms(patina*1000),maxPenetracionPie_mm:ms(penetracion*1000),
        maxXproyectada:ms(u),maxYproyectada:ms(v),rayosCortados:rayos,muestrasDentroDeMuro:muro,saltoCamara_mm:ms(saltoCamara*1000),
        tiempoJS_ms:{crear:ms(demora),mediana:est(.5),p95:est(.95),p99:est(.99),maximo:ms(muestras.at(-1)),porcentajeSobre16_67:ms(100*muestras.filter(q=>q>1000/60).length/muestras.length)}};
    console.log(caso.accion,caso.auxiliar,caso.duracion_s,margen,caso.errorPalmas_mm,caso.pico,caso.maxDerivaPie_mm,caso.saltoSaco_mm,caso.saltoCamara_mm,u.toFixed(3),v.toFixed(3),rayos,muro,caso.tiempoJS_ms.crear);
    casos.push(caso);
}
for(const aspect of [16/9,9/16])for(const cargar of [true,false])for(const n of [1,2])for(const ambos of [false,true])prueba(cargar,n,aspect,ambos);
actualizaciones.sort((a,b)=>a-b);
const q=f=>ms(actualizaciones[Math.min(actualizaciones.length-1,Math.floor(actualizaciones.length*f))]);
const tiempoJS_ms={n:actualizaciones.length,mediana:q(.5),p95:q(.95),p99:q(.99),maximo:q(1),
    porcentajeSobre16_67:ms(100*actualizaciones.filter(t=>t>1000/60).length/actualizaciones.length)};
console.log({tiempoJS_ms});
writeFileSync(process.env.SALIDA??new URL('porte.json',import.meta.url),JSON.stringify({hz,metodo:'Controlador de porte y transacción en copias de las posiciones 05 y 06. Tiempo JS en Node sin GPU ni dibujo del mapa.',partidas,tiempoJS_ms,casos},null,2)+'\n');
