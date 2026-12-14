/** Contraste de las líneas de visión del visor de movimiento con sus caras
 * reales. Se revisan ambos pies de las dos versiones, cuadro por cuadro. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {inicial,arte,req} from '../Oficio/original.mjs';
import {persona,sueloVisual as z} from '../../../PrototipoWeb/figuras.js';
import {recorte} from '../recorte.mjs';
import {casos,traza,ubicar,ang} from './tramos.mjs';
import {diseno,optica} from './optica.mjs';
const T=req('three'),control=inicial(arte);
const grabacion={retroceso:[100,164,120],giro:[204,268,135],carrera:[892,956,145]};
const visor=[],video=[],anterior=[];
for(const [id,,ruta,ini,clave,fin] of diseno){
    const {pasos}=traza(casos.find(x=>x[0]===ruta));
    const ajuste=optica({id,rumbo:ang(pasos[clave].m)});
    const {orbita,base,foco}=ajuste;
    const posiciones=pasos.slice(ini,fin+1).map(q=>q.p);
    const x=posiciones.map(p=>p[0]),y=posiciones.map(p=>p[1]);
    const xmin=Math.floor(Math.min(...x))-3,xmax=Math.ceil(Math.max(...x))+3;
    const ymin=Math.floor(Math.min(...y))-3,ymax=Math.ceil(Math.max(...y))+3;
    const suelo=new T.Mesh(recorte(T,xmin,ymax,2*(xmax-xmin)+1,2*(ymax-ymin)+1,z),
       new T.MeshBasicMaterial({side:T.DoubleSide}));
    const actores=[control.persona('elvira'),persona('elvira')];
    const lista=[];
    function camara(destino,desde,hasta,zoom=0,previa=false){
        const caso={id,desde,hasta,zoom,previa,rayos:0,cortes:0,cuadrosConCorte:0};
        destino.push(caso);lista.push(caso);
    }
    camara(visor,ini,fin);
    if(grabacion[id])camara(video,...grabacion[id]);
    if(id==='carrera'){
        camara(anterior,ini,fin,0,true);
        camara(anterior,...grabacion[id],true);
    }
    const rayo=new T.Raycaster(),ojo=new T.Vector3(),punto=ojo.clone(),dir=ojo.clone();
    const partes=[[0,.084,0],[0,.042,-.13],[0,.045,.055]];
    for(let i=0;i<=fin;i++){
        const q=pasos[i];
        for(const actor of actores)ubicar(actor,q,z);
        if(i<ini)continue;
        const [x,y]=q.p;
        for(const c of lista){
            if(i<c.desde||i>c.hasta)continue;
            const r=base*Math.exp(c.zoom*.001),a=orbita-(c.previa?Math.PI+1.9:0);
            const inclinacion=c.previa?.295:ajuste.inclinacion;
            ojo.set(x+r*Math.sin(a)*Math.cos(inclinacion),z(q.p)+foco+r*Math.sin(inclinacion),-y+r*Math.cos(a)*Math.cos(inclinacion));
            ojo.y=Math.max(ojo.y,z([ojo.x,-ojo.z])+.13);
            let oculto=false;
            for(const actor of actores)for(const pie of actor.userData.apoyos)for(const p of partes){
                punto.set(...p).applyMatrix4(pie.matrixWorld);
                dir.subVectors(punto,ojo);
                rayo.far=dir.length()-.001;
                rayo.set(ojo,dir.normalize());
                c.rayos++;
                if(rayo.intersectObject(suelo,false).length){oculto=true;c.cortes++}
            }
            if(oculto)c.cuadrosConCorte++;
        }
    }
}
const suma=(lista,k)=>lista.reduce((n,a)=>n+a[k],0);
const informe={puntos:'Tobillo, punta y talón de cada pie de las dos versiones frente a la malla visible. Se omite el último milímetro antes del punto de destino.',visor,video,anterior,
   rayosVisor:suma(visor,'rayos'),rayosVideo:suma(video,'rayos'),cortesVisor:suma(visor,'cortes'),cortesVideo:suma(video,'cortes')};
writeFileSync(new URL('./camara.json',import.meta.url),JSON.stringify(informe,null,2)+'\n');
console.log(informe);
assert.equal(informe.cortesVisor+informe.cortesVideo,0);
