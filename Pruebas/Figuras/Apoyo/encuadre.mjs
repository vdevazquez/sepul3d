/** Control de encuadre a 1280 × 720 con las matrices y la óptica de Stage.
 * Se contrasta además cada extremo con el cuadro enviado a Chromium. */
import assert from 'node:assert/strict';
import {writeFileSync,readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {World,C,spawn} from '../../../PrototipoWeb/motor.js';
import {main,hill,arranqueSubida} from '../../../PrototipoWeb/geo.js';
import {persona,sueloVisual} from '../../../PrototipoWeb/figuras.js';
import {ubicar,ang,dt} from './tramos.mjs';
import {req,web} from '../Oficio/original.mjs';
const T=req('three');
const rad=180/Math.PI;
const archivo=f=>JSON.parse(readFileSync(new URL(f,import.meta.url)));
const huella=f=>createHash('sha256').update(readFileSync(new URL(f,web))).digest('hex');
function generar(tipo){
    const manual=tipo==='teclas',d=spawn(),controles=[];
    if(manual){
        d.lab=true;d.entry=-1;d.p=hill.at(88.41);d.a=d.yaw=ang(88.41);
        const plan=[[20,0],[98,1],[71,-1],[53,1],[5,0],[38,1],[77,-1],[32,0],
            [71,1],[8,0],[22,-1],[5,0],[19,1],[46,0]];
        for(const [duracion,tecla] of plan)for(let j=0;j<duracion;j++)controles.push({y:tecla});
    }
    const w=new World(d),linea=tipo==='ruta'?main:hill;
    w.configure(false,true);
    if(!manual){
        // El HTML ya ha dibujado un cuadro antes de ejecutar reproducir.js.
        w.camera(dt,false,false);
        d.lab=true;
        if(tipo==='subida'){d.entry=-1;d.p=arranqueSubida.slice();d.a=d.yaw=-1.145}
        if(tipo==='ruta'){d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
        w.configure(false,true);w.updateNPCs();
        w.startWalk(linea);
    }
    const el=persona('elvira'),botas=el.userData.apoyos,cabeza=el.getObjectByName('Cabeza y tocado');
    const cam=new T.PerspectiveCamera(C.fovVertical,16/9,.052,740);
    const datos={cuadros:0,hombro:0,recortesCentro:0,recortesBorde:0,margenCabeza_px:720,
        margenBota_px:720,margenLateral_px:640,cabeceo_grados:0,indices:{}};
    const v=new T.Vector3(),pc=new T.Matrix4(),matriz=new T.Matrix4();
    let vuelta=false,fin=false,anterior;
    for(let j=0;j<10800&&!fin;j++){
        if(tipo==='ruta'&&(j===55||j===2820))assert.ok(w.act('mula',j===55?'tomar':'soltar').ok);
        const u=manual?controles[j]:tipo==='ruta'&&j>=2880&&j<3000?{turn:j<2940?.73:-.73,look:true}:{};
        w.step(dt,u);
        let vista=w.camera(dt,false,false);
        if(manual)fin=j===controles.length-1;
        else{
            if(!w.follow){
                assert.equal(w.info,'Fin del recorrido.');
                if(tipo==='subida'&&!vuelta){w.startWalk(hill,-1);vuelta=true}
                else fin=true;
            }
            vista=w.camera(0,false,false);
        }
        datos.cuadros++;
        if(vista.shoulder){datos.hombro++;continue}
        ubicar(el,{t:d.t,v:w.speed,p:d.p,a:d.a,ramal:d.s.ramal},sueloVisual);
        cam.position.set(vista.position[0],vista.z,-vista.position[1]);
        cam.rotation.set(-vista.pitch,-vista.yaw,0,'YXZ');
        cam.updateMatrixWorld();pc.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
        const pico=(nombre,val,minimo=true,pie=null)=>{
            if(minimo?datos[nombre]>val:datos[nombre]<val){
                datos[nombre]=val;
                datos.indices[nombre]={j,t:d.t,metro:linea.near(d.p).m,pie,camara:vista};
            }
        };
        if(j)pico('cabeceo_grados',Math.abs(vista.pitch-anterior)*rad,false);
        anterior=vista.pitch;
        let lateral=640;
        for(const [k,b] of botas.entries()){
            const a=b.geometry.attributes.position;
            v.setFromMatrixPosition(b.matrixWorld).applyMatrix4(pc);
            if(Math.abs(v.x)>1||Math.abs(v.y)>1)datos.recortesCentro++;
            let borde=Infinity;
            matriz.multiplyMatrices(pc,b.matrixWorld);
            for(let i=0;i<12;i++){
                v.fromBufferAttribute(a,i).applyMatrix4(matriz);
                borde=Math.min(borde,(1+v.y)*360);
                lateral=Math.min(lateral,(1-Math.abs(v.x))*640);
            }
            if(borde<0)datos.recortesBorde++;
            pico('margenBota_px',borde,true,k);
        }
        let superior=720;
        const c=cabeza.geometry.attributes.position;
        matriz.multiplyMatrices(pc,cabeza.matrixWorld);
        for(let i=0;i<c.count;i++){
            v.fromBufferAttribute(c,i).applyMatrix4(matriz);
            superior=Math.min(superior,(1-v.y)*360);
            lateral=Math.min(lateral,(1-Math.abs(v.x))*640);
        }
        pico('margenCabeza_px',superior);
        pico('margenLateral_px',lateral);
    }
    const previo=archivo('Control/Encuadre/'+tipo+'.json');
    console.log(tipo,datos.cuadros,datos.margenBota_px,datos.indices.margenBota_px.j,datos.margenCabeza_px,datos.cabeceo_grados);
    assert.ok(fin&&previo.cuadros===datos.cuadros&&datos.hombro===0);
    assert.ok(datos.margenBota_px>0&&datos.margenLateral_px>0&&datos.margenCabeza_px>0);
    datos.antes={recortesCentro:previo.fueraDelEncuadre,recortesBorde:previo.contornoFuera,maximoRecorte_px:previo.recorteContorno_px};
    return datos;
}
const resumen={sha256Motor:huella('motor.js'),sha256Figuras:huella('figuras.js'),vista:[1280,720],fovVertical:C.fovVertical,hz:60,casos:{}};
for(const tipo of ['teclas','ruta','subida'])resumen.casos[tipo]=generar(tipo);
writeFileSync(new URL('encuadre.json',import.meta.url),JSON.stringify(resumen,null,2)+'\n');
