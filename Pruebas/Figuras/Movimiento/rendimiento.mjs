/** Coste de animate en calle. Excluye la creación de mallas, la resolución
 * del mando, la matriz mundial, el paño de actuación y la presentación WebGL.
 */
import {cpus} from 'node:os';
import {writeFileSync} from 'node:fs';
import {antes,despues,T,firmas} from './modelo.mjs';
import {pruebas,ensayar} from './series.mjs';

const serie=[
    ...pruebas.andar(),
    ...pruebas.correr(),
    ...pruebas.bajada().slice(0,600),
    ...ensayar([[120,'w+'],[120,'w+',786],[48],[60,'w',-393],[96,'w+'],[96,'w+',393],[90,'a+'],[85]])
];
function ensayo(modelo,muestras){
    const actor=modelo.persona('elvira');
    const {userData:u}=actor;
    const inicio=process.cpuUsage(),hilo=process.threadCpuUsage();
    for(const d of serie){
        const {x,y,a,suelo}=d;
        const c=Math.cos(a),s=Math.sin(a),z=suelo(x,y);
        actor.position.set(x,z,-y);
        actor.rotation.y=-a;
        u.mando=d.mando;
        u.lab=d.lab;
        const terreno=(dx,dz)=>suelo(x+c*dx-s*dz,y-s*dx-c*dz)-z;
        const t=performance.now();
        u.animate(d.t,d.v,0,false,terreno);
        const real=performance.now()-t;
        if(muestras)muestras.push(real);
    }
    // La resolución de threadCpuUsage en algunos núcleos de Linux es
    // menor que el tiempo de una postura. Se integra el bucle completo.
    const ms=u=>.001*(u.user+u.system);
    return {cpu:ms(process.cpuUsage(inicio)),hilo:ms(process.threadCpuUsage(hilo))};
}
const resumen={node:process.version,three:T.REVISION,cpu:cpus()[0].model,firmas,
    unidad:'Milisegundos por animación de Elvira. CPU del bucle incluye colocación de raíz.',
    repeticiones:4,series:{}};
const tareas=[['antes',antes],['despues',despues]].map(([k,modelo])=>({
    nombre:k,modelo,muestras:[],cpu:0,hilo:0
}));
for(const t of tareas)ensayo(t.modelo);
for(let i=0;i<resumen.repeticiones;i++){
    tareas.reverse();
    for(const t of tareas){
        const {cpu,hilo}=ensayo(t.modelo,t.muestras);
        t.cpu+=cpu;
        t.hilo+=hilo;
    }
}
const red=n=>Number(n.toFixed(5));
function estadistica(m){
    m.sort((a,b)=>a-b);
    const n=m.length;
    const p=f=>red(m[Math.min(n-1,Math.floor(f*n))]);
    const largas=m.filter(x=>x>1000/60).length;
    return {mediana:p(.5),p95:p(.95),p99:p(.99),max:p(1),
        largas,porcentajeLargas:red(largas*100/n)};
}
for(const {nombre,muestras:m,cpu,hilo} of tareas){
    const n=m.length;
    resumen.series[nombre]={n,cpuBuclePorPaso:red(cpu/n),
        cpuHiloPorPaso:red(hilo/n),tiempoReal:estadistica(m)};
}
const texto=JSON.stringify(resumen,null,2)+'\n';
if(process.env.SALIDA)writeFileSync(process.env.SALIDA,texto);
console.log(texto);
