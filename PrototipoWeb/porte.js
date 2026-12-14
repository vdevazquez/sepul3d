/**
 * Transferencia de un solo saco de la misión. Todo es representación temporal.
 * La transacción, el reloj del mundo y la partida pertenecen al controlador.
 * En planta se usan [este, norte] en metros, en Three.js [este, cota, -norte].
 */
import * as T from 'three';
import {apoyar} from './sombraContacto.js';
import {persona,sueloVisual} from './figuras.js';
import {places,dist,lerp,wall,cameraRay,nearObstacle} from './geo.js';
import {angle,bearing,offset} from './motor.js';
const {sin,cos,abs,min,max,PI,hypot}=Math;
const sat=x=>min(1,max(0,x)),mezcla=(a,b,f)=>a+(b-a)*f;
const curva=x=>{x=sat(x);return x*x*(3-2*x)};
const fase=(t,a,b)=>curva((t-a)/(b-a));
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),Y=V(0,1,0);
const pt=v=>[v.x,-v.z],mundo=(p,y)=>V(p[0],y,-p[1]);
const angulo=(a,b,u)=>a+angle(b-a)*u;
const suavizar=u=>mezcla(u,curva(u),.28);
function suelo(p,a){
    const c=cos(a),s=sin(a),z=sueloVisual(p);
    return (x,d)=>sueloVisual([p[0]+c*x-s*d,p[1]-s*x-c*d])-z;
}
function aspecto(o){
    o.updateWorldMatrix(true,false);
    return {p:o.getWorldPosition(V()),q:o.getWorldQuaternion(Q()),s:o.getWorldScale(V())};
}
const raiz=(o,p,a)=>{
    o.position.copy(mundo(p,sueloVisual(p)));
    o.rotation.y=-a;
};

// Se usa el contorno orientado de los objetos de escena. La cabeza de la mula
// sobresale por delante de la albarda y requiere un rodeo algo más largo.
function obstaculos(w,carga) {
    const {m,ma,lab}=w.data;
    const rect=(p,a,lado,frente,trasera,h)=>{
        const c=cos(a),s=sin(a),cota=sueloVisual(p)+h;
        return (q,r,y)=>{
            if(y!==undefined&&y>cota)return false;
            const x=q[0]-p[0],n=q[1]-p[1],u=c*x-s*n,v=s*x+c*n;
            const dx=max(0,abs(u)-lado),dy=max(0,v-frente,-trasera-v);
            return dx*dx+dy*dy<r*r;
        };
    };
    const fijos=w.fixed?.slice(4)??[];
    const gente=(w.state.activos||[]).map(k=>w.pos[k]).filter(q=>dist(q,m)<10);
    if(!carga)for(let i=0;i<w.state.cola;i++)gente.push([25.65-.82*i,-37.4-.39*i]);
    const coronas=gente.map(p=>sueloVisual(p)+1.78);
    const animal=rect(m,ma,.39,1.31,.78,1.79);
    const destino=carga?rect(places.corral,PI,.75,.568,.568,1.63):rect(places.puesto,PI,.94,.52,.52,2.18);
    const prueba=(p,r=.34,y)=>wall(p,min(.29,r),lab,y)||animal(p,r,y)||destino(p,r,y)||
        gente.some((q,i)=>dist(q,p)<.226+r&&(y===undefined||y<coronas[i]-.06))||
        fijos.some(b=>nearObstacle(p,b,r)&&(y===undefined||y<sueloVisual(b[0])+b[2]));
    return {gente,coronas,prueba,animal,destino,lab,fijos};
}

// Grafo local de visibilidad. Solo propone apoyos alrededor de las dos figuras
// móviles. Nunca modifica las cotas, la calle o los puntos de interacción.
function trazar(A,B,obs,d,carga) {
    const base=carga?places.corral:places.puesto;
    const puntos=[A.p,B.p];
    for(const marco of [A,B]){
        const q=offset(marco.p,marco.a,-.43);
        puntos.push(q,offset(q,marco.a+PI*.5,.34),offset(q,marco.a-PI*.5,.34));
    }
    const cajas=[[d.m,d.ma,.39,1.31,.78],[base,PI,carga?.75:.94,carga?.568:.52,carga?.568:.52]];
    for(const [p,a,w,f,b] of cajas) {
        for(const s of [-1,1]) {
            for(const z of [-b,f]) {
                const dir=z>0?1:-1;
                for(const [u,v] of [[.60,.26],[.4,.51],[.04,.66]]) {
                    puntos.push(offset(offset(p,a,z+v*dir),a+PI*.5,s*(w+u)));
                }
            }
        }
    }
    for(const q of obs.gente) {
        if(dist(A.p,q)+dist(B.p,q)>dist(A.p,B.p)+3.6)continue;
        for(let i=0;i<6;i++)puntos.push(offset(q,PI*i/3,.88));
    }
    const n=puntos.length;
    const coste=new Float64Array(n),pred=new Int16Array(n),cerrado=new Uint8Array(n);
    const radio=(p,r)=>min(r,.213+.58*min(dist(p,A.p),dist(p,B.p)));
    let masCorta=null;
    for(const margen of [.46,.328,.239]) {
        const valido=(a,b)=>{
            const pasos=Math.ceil(dist(a,b)/.112);
            for(let i=1;i<pasos;i++){
                const q=lerp(a,b,i/pasos);
                if(obs.prueba(q,radio(q,margen)))return false;
            }
            return true;
        };
        coste.fill(Infinity);coste[0]=0;pred.fill(-1);cerrado.fill(0);
        for(let j=2;j<n;j++)if(obs.prueba(puntos[j],margen))cerrado[j]=1;
        for(let i=0;i<n;i++) {
            let minimo=Infinity,k=-1;
            for(let j=0;j<n;j++)if(!cerrado[j]&&coste[j]<minimo){minimo=coste[j];k=j}
            if(k<0||k===1)break;
            cerrado[k]=1;
            for(let j=1;j<n;j++) {
                if(cerrado[j])continue;
                const prev=pred[k]<0?A.a:bearing(puntos[pred[k]],puntos[k]);
                const a=bearing(puntos[k],puntos[j]);
                const valor=minimo+dist(puntos[k],puntos[j])+.19*abs(angle(a-prev))+(j===1?.19*abs(angle(B.a-a)):0)+.07;
                if(valor<coste[j]&&valido(puntos[k],puntos[j])) {coste[j]=valor;pred[j]=k}
            }
        }
        if(pred[1]>=0){
            const recorrida=[];
            for(let j=1;j>=0;j=pred[j])recorrida.unshift(puntos[j]);
            const longitud=recorrida.reduce((s,p,i)=>i?s+dist(p,recorrida[i-1]):0,0);
            const precio=coste[1]+(margen===.46?0:margen===.328?1.26:3.16);
            if(!masCorta||masCorta.precio>precio)masCorta={puntos:recorrida,margen,precio};
            if(longitud<1.46*dist(A.p,B.p)+.45)break;
        }
    }
    if(masCorta)return masCorta;
    // Espacio insuficiente para girarse con el saco. Mantener el último tramo
    // despejado por las reglas de la misión y comunicarlo en la inspección.
    return {puntos:[A.p,B.p],margen:0};
}

function caminar(geometria,A,B) {
    const apoyo=[{p:A.p,a:A.a,t:0}];
    const agregar=(p,a,dur)=>{
        const prev=apoyo.at(-1);
        apoyo.push({p,a:angulo(prev.a,a,1),t:prev.t+dur});
    };
    const girar=(p,a)=>{
        const prev=apoyo.at(-1).a,da=angle(a-prev);
        const n=Math.ceil((abs(da)-.42)/.92);
        for(let i=1;i<=n;i++)agregar(p,prev+da*i/n,.206+.05*abs(da)/n);
    };
    const ruta=geometria.puntos;
    for(let i=1;i<ruta.length;i++) {
        const p=ruta[i-1],q=ruta[i],d=dist(p,q);
        if(d<.05)continue;
        const rumbo=bearing(p,q),n=Math.ceil(d/.428);
        if(i===1||abs(angle(rumbo-apoyo.at(-1).a))>1.14)girar(p,rumbo);
        for(let j=1;j<=n;j++)agregar(lerp(p,q,j/n),rumbo,max(.20,d/n/1.49));
    }
    girar(B.p,B.a);
    agregar(B.p,B.a,.219);
    const duracion=apoyo.at(-1).t;
    const posicion=(i,u)=>{
        const a=apoyo[i],b=apoyo[min(i+1,apoyo.length-1)];
        return {p:lerp(a.p,b.p,u),a:angulo(a.a,b.a,u)};
    };
    const huella=({p,a},s)=>({p:offset(offset(p,a+PI/2,s*.112),a,-s*.039),a:a+s*.083});
    // El pie que avanza termina medio paso por delante de la pelvis. El otro
    // conserva sus coordenadas incluso mientras gira la cadera.
    const huellas=[[-1,1].map(s=>huella(A,s))];
    for(let i=0;i<apoyo.length-1;i++){
        const pies=huellas.at(-1).slice(),lado=i%2;
        pies[lado]=huella(posicion(i+1,.5),lado*2-1);
        huellas.push(pies);
    }
    return {duracion,pisadas:apoyo.slice(1).map(p=>p.t),muestreo(t){
        let i=0;
        while(i+2<apoyo.length&&t>=apoyo[i+1].t)i++;
        const a=apoyo[i],b=apoyo[i+1],u=sat((t-a.t)/(b.t-a.t));
        const giro=dist(a.p,b.p)<.01;
        const estado=posicion(i,giro?curva(u):suavizar(u));
        const ca=cos(estado.a),sa=sin(estado.a);
        estado.huellas=huellas[i].map((h,k)=>{
            const otro=huellas[i+1][k],v=curva(u),q=lerp(h.p,otro.p,v);
            const x=q[0]-estado.p[0],n=q[1]-estado.p[1];
            const alza=h===otro?0:sin(PI*u)**2*min(.112,.051+.067*dist(h.p,otro.p));
            return [ca*x-sa*n,-sa*x-ca*n,alza,estado.a-angulo(h.a,otro.a,v)];
        });
        estado.vaiven=(i%2===0?1:-1)*sin(u*PI);
        estado.bote=.021*sin(u*PI)**2;
        return estado;
    }};
}

// Elegir un contraplano lateral con visibilidad del punto de contacto. Se
// comparan posiciones a lo largo del trayecto, incluidos los extremos.
function encuadre(marcha,A,B,obs,aspecto,quieta,cargando,lado) {
    const distancia=max(2.40,1.39/max(.35,aspecto));
    const objetivo=(pose,alcance)=>offset(pose.p,pose.a,.52*alcance);
    const faseCamara=f=>curva(cargando?f:(f-.39)/.61);
    const poste=[places.puesto[0]-lado*.831,places.puesto[1]+.416];
    const muestras=Array.from({length:17},(_,i)=>{
        const f=i/16,q=marcha.muestreo(marcha.duracion*f);
        const r=i===0?A.fondo:i===16?B.fondo:.385;
        const p=objetivo(q,r),saco=offset(q.p,q.a,r);
        return {q,p,saco,h:sueloVisual(q.p)+.993,f};
    });
    let coste=Infinity,mejor;
    for(let i=0;i<24;i++) {
        const a=i*PI/12;
        for(const giro of quieta?[0]:[0,-PI/4,PI/4,-PI*.5,PI*.5,-PI*.75,PI*.75]){
            let precio=abs(giro)*1.6;
            for(let j=0;j<muestras.length;j++){
                const {q,p,h,f,saco}=muestras[j],dir=a+giro*faseCamara(f),e=offset(p,dir,distancia),z=h+.96;
                const limite=j===0||j===16;
                const peso=limite?6:1;
                const lateral=abs(sin(dir-q.a)),frente=cos(dir-q.a);
                precio+=peso*(1-lateral+.31*max(0,-frente));
                // El carro se abre por los costados. El eje de la cámara entra
                // entre los montantes desde el lado contrario al saco.
                if(cargando&&j===0)precio+=120*abs(angle(dir-(A.a+PI-lado*.71)));
                if(!cargando&&j===16)precio+=(quieta?12:85)*abs(angle(dir-(PI+lado*.55)));
                if(!cargando&&f>.69){
                    const dx=e[0]-saco[0],dy=e[1]-saco[1];
                    const u=sat(((poste[0]-saco[0])*dx+(poste[1]-saco[1])*dy)/(dx*dx+dy*dy));
                    const sep=hypot(poste[0]-saco[0]-u*dx,poste[1]-saco[1]-u*dy);
                    precio+=max(0,.154-sep)*277;
                }
                // Una persona de la cola puede quedar entre el objetivo y el
                // saco durante la marcha. Valorarla aparte del volumen de mesa.
                for(let l=0;l<obs.gente.length;l++) {
                    const otro=obs.gente[l];
                    if(dist(otro,p)>distancia+.40)continue;
                    const dx=e[0]-p[0],dy=e[1]-p[1];
                    const u=sat(((otro[0]-p[0])*dx+(otro[1]-p[1])*dy)/(dx*dx+dy*dy));
                    const z0=obs.coronas[l];
                    if(h+.25+.71*u>z0+.05)continue;
                    const separacion=hypot(otro[0]-p[0]-u*dx,otro[1]-p[1]-u*dy);
                    precio+=(limite?2:1)*min(25,max(0,(.58-separacion)*62));
                }
                if(obs.prueba(e,.16,z))precio+=peso*10;
                if(cameraRay(p,h,e,z,obs.lab,obs.fijos)<.997)precio+=peso*14;
                for(let k=1;k<=8;k++) {
                    const u=k/9,v=lerp(saco,e,u);
                    if(obs.prueba(v,.068,mezcla(h+.1,z,u))||dist(q.p,v)<.197) {precio+=peso*3;break}
                }
                if(precio>=coste)break;
            }
            if(precio<coste){coste=precio;mejor=[a,giro]}
        }
    }
    const [a,giro]=mejor;
    return (cam,estado,f,r)=>{
        const p=objetivo(estado,r),y=sueloVisual(estado.p)+.993;
        const ideal=offset(p,a+giro*faseCamara(f),distancia);
        const t=cameraRay(p,y,ideal,y+.96,obs.lab,obs.fijos);
        cam.position.copy(mundo(lerp(p,ideal,t),y+.96*t));
        cam.lookAt(mundo(p,y));cam.updateMatrixWorld(true);
    };
}

/** Llamar a actualizar(t) después de colocar los actores y antes de renderizar.
 * La selección acepta S1 y S2. liberar() es idempotente y admite cancelación.
 */
export function iniciarPorte(stage,world,idSaco,cargando) {
    const numero=Number(String(idSaco).replace(/^S/i,''));
    if(numero!==1&&numero!==2)throw new Error('El porte requiere S1 o S2');
    const {scene,cam,nodes,shadows,labels}=stage,d=world.data,k='S'+numero;
    const lado=numero===1?-1:1,base=cargando?'corral':'puesto',titulo='Saco '+numero;
    const instantanea={...d.s.sacos};
    const animal=nodes.mula,mesa=nodes[base],punto=places[base];
    const originalA=(cargando?mesa:animal).getObjectByName(titulo);
    const originalB=(cargando?animal:mesa).getObjectByName(titulo);
    const originalMula=animal.getObjectByName(titulo);
    const pesos=['S1','S2'].map(n=>Number(instantanea[n]==='mula'));
    const gMula=suelo(d.m,d.ma),gBase=suelo(punto,PI);
    // Stage actualiza la guiñada sobre los ángulos de Euler existentes. Guardar
    // los tres, pues al descomponer un cuaternión con 180° de guiñada cambian
    // los otros dos y la siguiente actualización puede invertir el puesto.
    const estadoObjeto=o=>({p:o.position.clone(),r:o.rotation.clone(),visible:o.visible});
    const restaurar=(o,e)=>{o.position.copy(e.p);o.rotation.copy(e.r);o.visible=e.visible};
    const anteriores=[cam,mesa,animal,originalA,originalB,nodes.elvira,shadows?.elvira,stage.marker,...(stage.cord??[])].filter(Boolean).map(o=>[o,estadoObjeto(o)]);
    const etiquetas=Object.values(labels??{}).map(l=>[l,l.hidden]);
    const abiertos=d.s.intrusion||d.s.permiso||d.s.pacto||d.s.reparacionTardia;
    const dibujarBase=()=>{
        raiz(mesa,punto,PI);
        mesa.userData.animate(d.t,0,cargando?Object.values(instantanea).filter(x=>x==='corral').length:world.state.pan,abiertos,gBase,instantanea);
    };
    const dibujarAnimal=(delta,peso)=>{
        raiz(animal,d.m,d.ma);
        pesos[numero-1]=peso;
        animal.userData.animate(d.t+delta,0,world.state.carga,d.s.ramal,gMula,instantanea,pesos);
    };
    const actor=persona('elvira');
    actor.name='Elvira · porte';
    actor.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});
    // Se comparte la geometría del saco fijo. Solo se dibuja un ejemplar de su ID.
    const saco=originalA.clone();
    saco.visible=true;saco.name='Traslado · '+k;
    const sombra=shadows?.elvira?.clone();
    if(sombra){sombra.geometry=sombra.geometry.clone();scene.add(sombra)}
    scene.add(actor,saco);
    dibujarBase();dibujarAnimal(0,cargando?0:1);
    const obs=obstaculos(world,cargando);
    const soporte=(o,a,r)=>({p:offset(pt(o.getWorldPosition(V())),a,-r),a,fondo:r});
    const perpendicular=d.ma-lado*PI/2;
    let asiento=soporte(originalMula,perpendicular,.488);
    // Si hay poco espacio en el costado elegido, entrar en diagonal o acercar
    // las botas a la albarda antes de valorar el recorrido alrededor del animal.
    if(obs.prueba(asiento.p,.25)){
        buscar: for(const margen of [.267,.241,.216])for(const ang of [0,.28,-.28,.51,-.51,.75,-.75]){
            for(const r of [.478,.432,.39,.538]){
                const opcion=soporte(originalMula,perpendicular+ang,r);
                if(!obs.prueba(opcion.p,margen)){
                    asiento=opcion;
                    break buscar;
                }
            }
        }
    }
    const sobreMesa=mesa.getObjectByName(titulo);
    let mesaPie;
    if(cargando){
        const frente=soporte(sobreMesa,0,.858),detras=soporte(sobreMesa,PI,.858);
        mesaPie=obs.prueba(frente.p,.215)&&!obs.prueba(detras.p,.215)?detras:frente;
    }else{
        mesaPie=soporte(sobreMesa,lado*PI/2,.559);
    }
    const [A,B]=cargando?[mesaPie,asiento]:[asiento,mesaPie];
    const geometria=trazar(A,B,obs,d,cargando), marcha=caminar(geometria,A,B);
    const rodada=encuadre(marcha,A,B,obs,cam.aspect,stage.opt?.gentle,cargando,lado);
    const pasajeros=[];
    for(const k of ['paso0','paso1']) {
        if(!nodes[k]?.visible)continue;
        const q=pt(nodes[k].position);
        for(let i=0;i<=24;i++)if(dist(marcha.muestreo(marcha.duracion*i/24).p,q)<1.53){
            for(const o of [nodes[k],shadows?.[k]])if(o){
                pasajeros.push(o);anteriores.push([o,estadoObjeto(o)]);
            }
            break;
        }
    }
    const toma=.53,salida=1.36,llegada=salida+marcha.duracion,deja=llegada+.83,duracion=deja+.63;
    let liberado=false;
    const objetivos=[V(),V()];
    const rayo=new T.Raycaster(),puntoPalma=V(),desde=V(),hacia=V();
    const marcas={toma,salida,llegada,deja,pisadas:marcha.pisadas.map(t=>t+salida)};
    const inspeccion={actor,saco,objetivos,marcas,ruta:geometria.puntos,margen:geometria.margen};
    function actualizar(t) {
        if(liberado)return;
        t=max(0,min(duracion,t));
        const u=fase(t,toma,salida), v=fase(t,llegada,deja);
        const cerrar=fase(t,.06,toma)*(1-fase(t,deja+.044,duracion-.03));
        const avance=sat((t-salida)/marcha.duracion);
        const pose=marcha.muestreo(t-salida);
        const peso=cargando?fase(t,deja-.227,deja+.065):1-fase(t,toma,toma+.17);
        const aire=u-v, sostener=fase(t,toma,toma+.25)*(1-fase(t,deja-.18,deja+.047));
        const recoge=fase(t,0,toma-.04)*(1-u), deposita=v*(1-fase(t,deja+.12,duracion));
        const baja=cargando?recoge:0, alto=cargando?deposita:recoge,media=cargando?0:deposita;
        const flexion=.153*baja+.058*media+.031*alto+.042*sostener-pose.bote;
        const inclina=.054+.757*baja+.265*media+.12*alto+.035*sostener;
        const terreno=suelo(pose.p,pose.a);
        raiz(actor,pose.p,pose.a);
        nodes.elvira.visible=false;
        if(shadows?.elvira)shadows.elvira.visible=false;
        if(stage.marker)stage.marker.visible=false;
        for(const n of stage.cord??[])n.visible=false;
        for(const n of pasajeros)n.visible=false;
        for(const [l] of etiquetas)l.hidden=true;
        dibujarBase();
        dibujarAnimal(.47*sin(PI*t/duracion),peso);
        mesa.visible=animal.visible=true;
        originalA.visible=originalB.visible=false;
        const ancla=aspecto(t<salida?originalA:originalB);
        const posicion=offset(pose.p,pose.a,.392);
        const sobreTablero=cargando?0:fase(t,llegada-1.42,llegada-.6);
        const porte=mundo(posicion,actor.position.y+.832+pose.bote+.004*sin(10*t)+.175*sobreTablero);
        const lateral=offset(posicion,pose.a+PI*.5,.019*pose.vaiven);
        porte.x=lateral[0];porte.z=-lateral[1];
        const or=Q().setFromAxisAngle(Y,PI-pose.a).multiply(Q().setFromEuler(new T.Euler(-.066,.018*pose.vaiven,.036*pose.vaiven)));
        const desliza=t<salida?fase(t,toma+.175,salida):1-fase(t,llegada,deja-.19);
        saco.position.lerpVectors(ancla.p,porte,desliza);
        saco.position.y=mezcla(ancla.p.y,porte.y,aire)+.162*sin(PI*aire);
        saco.quaternion.slerpQuaternions(ancla.q,or,desliza);
        saco.scale.copy(ancla.s).lerp(V(.978,1.008,.972),desliza);
        saco.scale.y*=1-.022*sin(PI*sat((t-deja+.028)/.166))**2;
        // La mano toma el costado de la elipse incluso cuando cambia el ángulo
        // de la tela en la albarda. La posición objetivo es el centro de palma.
        const derecha=V(cos(pose.a),0,sin(pose.a));
        const local=derecha.clone().applyQuaternion(saco.quaternion.clone().invert());
        const radio=1/hypot(local.x/(.201*saco.scale.x),local.z/(.173*saco.scale.z));
        const eje=Y.clone().applyQuaternion(saco.quaternion);
        for(let i=0;i<2;i++) {
            const s=i*2-1;
            objetivos[i].copy(saco.position).addScaledVector(eje,(.19+s*.036)*saco.scale.y).addScaledVector(derecha,(radio+.039)*s);
        }
        const desnivel=min(.49,max(0,actor.position.y+.925-min(objetivos[0].y,objetivos[1].y)))*(cargando?v:1-u)*cerrar;
        const gesto={tiempo:t,suelo:terreno,huellas:pose.huellas,objetivos,cerrar,
            flexion:flexion+.641*desnivel,inclina:inclina+1.12*desnivel,
            vaiven:pose.vaiven,mirada:-.105*cerrar+.05*aire};
        saco.updateMatrixWorld(true);
        for(let pase=0;pase<3;pase++){
            actor.userData.porte(gesto);
            actor.updateMatrixWorld(true);
            if(pase===2||cerrar<.82)break;
            // Medir la tela y la palma contra sus propios triángulos. A la
            // aproximación elíptica le faltan costuras, pliegues y el pulgar.
            let cambio=false;
            for(let i=0;i<2;i++) {
                const mano=actor.userData.palmas[i];
                mano.getWorldPosition(puntoPalma);
                hacia.copy(derecha).multiplyScalar(i? -1:1);
                rayo.set(puntoPalma,hacia);
                const tela=rayo.intersectObject(saco,false)[0];
                rayo.set(desde.copy(puntoPalma).addScaledVector(hacia,.082),hacia.negate());
                const piel=rayo.intersectObject(mano.parent,false)[0];
                if(!piel||!tela)continue;
                const error=tela.distance+piel.distance-.082+.002;
                if(abs(error)>.00022){
                    cambio=true;
                    objetivos[i].addScaledVector(hacia,-max(-.025,min(.025,error))*fase(cerrar,.82,1));
                }
            }
            if(!cambio)break;
        }
        if(sombra)apoyar(sombra,actor,terreno);
        rodada(cam,pose,avance,mezcla(t<salida?A.fondo:B.fondo,.392,desliza));
        inspeccion.cerrar=cerrar;inspeccion.peso=peso;
    }
    function liberar(){
        if(liberado)return;
        liberado=true;
        actor.removeFromParent();saco.removeFromParent();
        actor.traverse(o=>{if(o.isMesh)o.geometry.dispose()});
        if(sombra){sombra.removeFromParent();sombra.geometry.dispose()}
        dibujarBase();dibujarAnimal(0,cargando?0:1);
        for(const [o,e] of anteriores)restaurar(o,e);
        for(const [l,hidden] of etiquetas)l.hidden=hidden;
        cam.updateMatrixWorld(true);
    }
    return {duracion,actualizar,liberar,inspeccion};
}
