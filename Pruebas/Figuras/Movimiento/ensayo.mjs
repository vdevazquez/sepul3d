/** Comparativa mecánica de las dos figuras de calle.
 * Node 24, un paso por cada 1/60 s. Distancias en mm y ángulos en grados.
 */
import {writeFileSync,readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {antes,despues,T,geo,archivo,firmas} from './modelo.mjs';
import {informe,medir,corte,rad} from './medir.mjs';
import {grupos,identidad} from './series.mjs';

const {max,min,hypot,abs,atan2}=Math;
const {wall,wallTramo}=geo;
const {Vector3}=T;
const v=new Vector3(),punto=new Vector3();
const hash=x=>createHash('sha256').update(x).digest('hex');
const redondear=n=>Number(n.toFixed(7));

function seccion() {
    return {secuencias:0,posturas:0,medidas:{}};
}
function analizar(serie,nombre,modelo,grupo){
    const actor=modelo.persona(identidad(nombre));
    const medirPose=medir(actor),solapamiento=corte(...actor.userData.apoyos);
    const cabeza=actor.getObjectByName('Cabeza y tocado');
    const muestras=[];
    let i=0,anterior;
    grupo.secuencias++;
    function medirMax(k,valor,limite=null){
        if(!Number.isFinite(valor))throw Error(nombre+' '+i+' '+k);
        const r=grupo.medidas[k]??={max:-Infinity,n:0,limite,superan:0};
        r.n++;
        if(valor>r.max)Object.assign(r,{max:valor,nombre,i});
        if(limite!==null&&valor>limite)r.superan++;
    }
    for(const d of serie){
        const f=medirPose(d);
        if(d.ocultar){i++;continue}
        if(serie.length===500)muestras.push(f);
        const [iz,de]=f.pies;
        const p=[d.x,d.y],muro=d.lab!==undefined?wall(p,.95,d.lab,d.suelo(...p)+.08):null;
        const cerca=muro&&muro.d<.50;
        if(cerca)medirMax('cercania',muro.d*1000);
        const cx=actor.worldToLocal(cabeza.getWorldPosition(v)).x;
        medirMax('cabezaLateral',abs(cx)*1000);
        if(f.v<1.7)medirMax('aire',min(iz.libre,de.libre)*1000,1);
        medirMax('cruce',max(0,1000*(iz.b.x-de.b.x)),0);
        medirMax('bota',solapamiento(),.5);
        const zpie=de.b.z-iz.b.z,zpalma=de.h.z-iz.h.z;
        if(abs(zpie)>.38&&!d.ramal)medirMax('homolateral',zpie*zpalma>0?abs(zpalma*1000):0,0);
        if(anterior){
            f.dy=1000*(f.cintura.y-anterior.cintura.y);
            medirMax('cambioAltura',abs(f.dy));
            if(anterior.dy!==undefined)medirMax('segundaDiferencia',abs(f.dy-anterior.dy));
        }
        for(const [k,q] of f.pies.entries()){
            const pie=actor.userData.apoyos[k];
            const u=pie.userData,xyz=pie.geometry.attributes.position;
            q.matriz=pie.matrixWorld.clone();
            q.apoyo=q.libre<1e-6;
            q.bisagra=u.bisagra;
            let suela=Infinity,menor=Infinity,dentro=0;
            const posible=muro&&hypot(q.b.x,q.b.z)+.193>muro.d;
            for(let n=0;n<xyz.count;n++){
                const pt=v.fromBufferAttribute(xyz,n).applyMatrix4(pie.matrixWorld);
                const h=(pt.y-d.suelo(pt.x,-pt.z))*1000;
                if(xyz.getY(n)<1e-6)suela=min(suela,h);
                menor=min(menor,h);
                if(posible&&hypot(pt.x-d.x,-pt.z-d.y)>muro.d){
                    const tr=wallTramo(p,[pt.x,-pt.z],.012,d.lab);
                    if(tr&&tr.d<1e-6){
                        const zona=wall([pt.x,-pt.z],.8,d.lab,pt.y);
                        if(zona&&zona.id===tr.id)dentro=max(dentro,zona.d*1000);
                    }
                }
            }
            if(u.testigoMundo){
                const [x,y,t]=u.testigoMundo;
                suela=min(suela,1000*(y-d.suelo(x,-t)));
            }
            medirMax('incision',max(0,-menor),1);
            medirMax('desfaseTobillo',q.desfase*1000,.02);
            if(q.apoyo)medirMax('hueco',max(0,suela),.4);
            const eje=v.set(1,0,0).applyQuaternion(pie.quaternion);
            const yaw=abs(atan2(-eje.z,eje.x)*rad);
            medirMax('torsion',yaw);
            if(q.apoyo)medirMax('torsionFija',yaw);
            if(d.lab!==undefined){
                medirMax('botaPared',dentro,.5);
                if(q.apoyo)medirMax('apoyoPared',dentro,.5);
            }
            if(cerca){
                const mano=q.mano;
                const tr=wallTramo(p,[mano.x,-mano.z],.012,d.lab);
                const impacto=tr&&tr.d<1e-6?wall([mano.x,-mano.z],.8,d.lab,mano.y):null;
                const misma=impacto&&impacto.id===tr.id&&hypot(impacto.c[0]-tr.c[0],impacto.c[1]-tr.c[1])<.3;
                medirMax('palmaPared',misma?impacto.d*1000:0,.5);
            }
            const ant=anterior?.pies[k];
            if(!ant)continue;
            const ds=q.origen.distanceTo(ant.origen)*1000;
            medirMax('giroBota',q.rot.angleTo(ant.rot)*rad);
            medirMax('cambioBota',ds);
            medirMax('cambioRodilla',q.rodilla.distanceTo(ant.rodilla)*1000);
            medirMax('cambioPalma',q.mano.distanceTo(ant.mano)*1000);
            if(q.contacto&&ant.contacto)medirMax('deriva',ds,.05);
            if(q.apoyo&&ant.apoyo){
                const z=q.bisagra||ant.bisagra||0;
                const previo=v.set(0,0,z).applyMatrix4(ant.matriz);
                const actual=punto.set(0,0,z).applyMatrix4(q.matriz);
                medirMax('pivote',hypot(actual.x-previo.x,actual.z-previo.z)*1000,.05);
            }
            if(cerca){
                medirMax('velozPared',ds);
                if(f.v<.1)medirMax('pivotaPared',ds);
                if(f.v<1.5)medirMax('lentoPared',ds);
                if(q.apoyo)medirMax('aterrizaPared',ds);
                if(ant.apoyo)medirMax('despegaPared',ds);
            }
        }
        anterior=f;
        grupo.posturas++;
        i++;
    }
    if(muestras.length) (grupo.rectas??={})[nombre]=informe(muestras);
}
const sha=nombre=>hash(readFileSync(archivo(nombre)));
const ejecucion={node:process.version,three:T.REVISION,hz:60,firmas:{...firmas},series:{}};
for(const k of ['motor.js','viraje.js','geo.js','control.json','pisadas.js'])ejecucion.firmas[k]=sha(k);
const opciones=process.argv.slice(2).filter(n=>n!=='--informativo');
const nombres=opciones.length?opciones:Object.keys(grupos);
for(const nombre of nombres){
    const a=seccion(),b=seccion();
    const huella=createHash('sha256');
    for(const [k,traza] of grupos[nombre]()){
        huella.update(JSON.stringify([k,traza]));
        if(!process.env.SOLO_B)analizar(traza,k,antes,a);
        analizar(traza,k,despues,b);
    }
    const firma=huella.digest('hex');
    ejecucion.series[nombre]={firma,antes:a,despues:b};
    console.log(nombre,b.secuencias,b.posturas,...Object.entries(b.medidas).filter(([k,v])=>v.superan).map(([k,v])=>k+'='+v.superan+' en '+v.nombre+' '+v.i));
    for(const r of [a,b])for(const x of Object.values(r.medidas))x.max=redondear(x.max);
}
const texto=JSON.stringify(ejecucion,null,2)+'\n';
if(process.env.SALIDA)writeFileSync(process.env.SALIDA,texto);
else console.log(texto);
if(!process.argv.includes('--informativo')&&Object.values(ejecucion.series).some(par=>
    Object.values(par.despues.medidas).some(x=>x.superan>0)
))process.exitCode=1;
