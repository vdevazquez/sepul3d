/** Genera una traza independiente de la animación. Las velocidades pedidas
 * al motor respetan su limitación en la escalera. Los ensayos de eje incluyen
 * también la carrera libre sobre la malla, sin tocar el control del juego. */
import {hill} from '../../../PrototipoWeb/geo.js';
import {World,bearing,C,angle} from '../../../PrototipoWeb/motor.js';
import {sueloVisual as z} from '../../../PrototipoWeb/figuras.js';
export const dt=1/60;
export const grado=m=>(z(hill.at(m+.5))-z(hill.at(m-.5)))*100;
export const ang=(m,signo=1)=>bearing(hill.at(m-signo*.27),hill.at(m+signo*.27));
export const redondear=n=>+n.toFixed(5);
const detener=(n,accion)=>{for(let i=0;i<Math.round(60*n);i++)accion()};
const planes={
    alto:[85.11,[90.03,.61],[88.17,.057],[90.07,.145],[86.99,.53],[89.96,.057],[92.38,.46],[89.88,.59],[87.57,.96]],
    bajo:[.56,[3.64,.52],[1.42,.09],[3.58,.22],[5.41,.4],[3.73,.63],[.42,.7]]
};
export const casos=[
    ...['andar','correr'].flatMap(modo=>[
        ['subir_'+modo,'juego',modo,'subir'],
        ['bajar_'+modo,'juego',modo,'bajar'],
        ['giros_altos_'+modo,'juego',modo,'alto'],
        ['giros_bajos_'+modo,'juego',modo,'bajo'],
        ['retroceso_'+modo,'teclas',modo,'alto'],
        ['eje_arriba_'+modo,'eje',modo,'subir'],
        ['eje_abajo_'+modo,'eje',modo,'bajar']
    ])
];
function fila(t,v,p,a) {
    const m=hill.near(p).m;
    return {t,v,p,a,m,s:grado(m)};
}
export function traza([nombre,tipo,modo,via]){
    const pasos=[],meta=[],vel=C[modo];
    const plan=via==='subir'?[0,[hill.length,.93]]:via==='bajar'?[hill.length,[0,.93]]:planes[via];
    let tope=0;
    if(tipo==='eje'){
        const s=via==='subir'?1:-1;
        for(let i=0;i*dt*vel<hill.length;i++){
            const t=i*dt,m=plan[0]+s*t*vel;
            pasos.push(fila(t,vel,hill.at(m),ang(m,s)));
        }
        // El estrés mantiene la velocidad sin freno artificial en el extremo.
        return {nombre,tipo,modo,via,vel,meta,pasos};
    }
    const w=new World(),d=w.data;
    const inicio=tipo==='teclas'?88.41:plan[0];
    d.lab=true;d.p=hill.at(inicio);d.entry=-1;
    d.a=d.yaw=ang(inicio,via==='bajar'?-1:1);
    w.configure(false,true);
    function paso(u={}) {
        w.step(dt,u);
        pasos.push(fila(d.t,w.speed,d.p,d.a));
        if(++tope>180*60)throw Error('Exceso de tiempo '+nombre);
    }
    detener(.34,paso);
    if(tipo==='teclas'){
        // Pulsación hacia atrás sin girar primero la vista, seguida por
        // arranques cortos y frenada sobre la parte más inclinada.
        for(const [duracion,tecla] of [[1.63,1],[1.18,-1],[.89,1],[.09,0],[.64,1],[1.28,-1],[.53,0],[1.19,1],[.14,0],[.37,-1],[.075,0],[.31,1],[.77,0]]){
            detener(duracion,()=>paso({y:tecla,run:modo==='correr'}));
            meta.push({instante:redondear(d.t),tecla,metro:redondear(hill.near(d.p).m)});
        }
    } else for(const [fin,espera] of plan.slice(1)){
        const signo=Math.sign(fin-hill.near(d.p).m);
        w.startWalk(hill,signo,vel,fin);
        while(w.follow)paso();
        meta.push({fin:redondear(fin),segundo:redondear(d.t),error_m:redondear(Math.abs(fin-hill.near(d.p).m)),alto:w.info});
        detener(espera,paso);
    }
    return {nombre,tipo,modo,via,vel,meta,pasos};
}
export function ubicar(o,paso,altura=z){
    const {t,v,p:[x,y],a}=paso,h=altura([x,y]),sa=Math.sin(a),ca=Math.cos(a);
    o.position.set(x,h,-y);o.rotation.y=-a;
    o.userData.animate(t,v,0,!!paso.ramal,(u,w)=>altura([x+ca*u-sa*w,y-sa*u-ca*w])-h);
    o.updateMatrixWorld(true);
}
