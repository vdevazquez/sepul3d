/** Cerca del suelo pueden apreciarse pequeñas correcciones de posición aun
 * cuando el planificador ya ha liberado el anclaje. Se miden por geometría,
 * sin usar el estado de vuelo para decidir si la suela está cerca.
 */
import {writeFileSync} from 'node:fs';
import {antes,despues,T,firmas} from './modelo.mjs';
import {grupos,identidad} from './series.mjs';
import {medir} from './medir.mjs';
const {min,max,hypot}=Math;
const r=x=>Number(x.toFixed(5));
const punto=new T.Vector3(),v=new T.Vector3();
const modelo=process.env.ANTES?antes:despues;
function estado(pie,d){
    const u=pie.userData,M=pie.matrixWorld;
    let h=Infinity;
    for(const n of u.contorno){
        const p=punto.copy(n).applyMatrix4(M);
        h=min(h,p.y-d.suelo(p.x,-p.z));
    }
    return {M:M.clone(),h:h*1000,eje:u.bisagra||0,anclado:(u.despeje??u.vuelo)<1e-6,
        x:u.X,z:u.Z};
}

const resumen={firmas,modelo:process.env.ANTES?'antes':'despues',series:{}};
const seleccion=process.argv.slice(2);
for(const nombre of seleccion.length?seleccion:Object.keys(grupos)){
    const datos=resumen.series[nombre]={n:0};
    for(const [k,serie] of grupos[nombre]()){
        const o=modelo.persona(identidad(k)),paso=medir(o);
        let previa;
        for(const [i,d] of serie.entries()){
            paso(d);
            if(d.ocultar)continue;
            datos.n++;
            const actual=o.userData.apoyos.map(p=>estado(p,d));
            if(previa)for(const [lado,q] of actual.entries()){
                const p=previa[lado];
                if(min(q.h,p.h)>1)continue;
                const z=q.eje||p.eje;
                const a=punto.set(0,0,z).applyMatrix4(p.M);
                const b=v.set(0,0,z).applyMatrix4(q.M);
                const pxz=1000*hypot(a.x-b.x,a.z-b.z);
                const xz=1000*hypot(q.x-p.x,q.z-p.z);
                const girando=p.eje&&q.eje&&p.eje!==q.eje;
                function contar(clase){
                    const c=datos[clase]??={n:0,supera2mm:0,supera10mm:0,max:-1};
                    c.n++;
                    const mm=girando?xz:pxz;
                    if(mm>2)c.supera2mm++;
                    if(mm>10)c.supera10mm++;
                    if(mm>c.max)Object.assign(c,{max:mm,k,i,lado,h0:r(p.h),h1:r(q.h),
                        v:r(d.v),estado:[+p.anclado,+q.anclado],base:r(xz),pivote:r(pxz)});
                }
                if(max(q.h,p.h)<=1){
                    contar('hasta1mm');
                    if(d.v<1.7)contar('bajaVelocidad');
                    if(p.anclado&&q.anclado)contar('fijo');
                    else if(p.anclado)contar('alzar');
                    else if(q.anclado)contar('recibir');
                    else contar('traslado');
                }else if(p.h<=1)contar('primerVuelo');
                else contar('ultimoVuelo');
            }
            previa=actual;
        }
    }
    for(const [k,q] of Object.entries(datos))if(k!=='n')q.max=r(q.max);
    console.log(nombre,datos.n,...Object.entries(datos).filter(([k,q])=>q.supera2mm).map(([k,q])=>k+'='+q.supera2mm+'/'+q.n+' '+q.max+' mm'));
}
const texto=JSON.stringify(resumen,null,2)+'\n';
if(process.env.SALIDA)writeFileSync(process.env.SALIDA,texto);
else console.log(texto);
