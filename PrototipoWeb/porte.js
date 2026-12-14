/**
 * Transferencia de un solo saco de la misión. Todo es representación temporal.
 * La transacción, el reloj del mundo y la partida pertenecen al controlador.
 * En planta se usan [este, norte] en metros, en Three.js [este, cota, -norte].
 */
import * as T from 'three';
import {apartarMula} from './apartarMula.js';
import {cederPaso} from './cederPaso.js';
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
    if(!carga)for(let i=0;i<w.state.cola;i++)gente.push(w.pos['fila'+i]);
    const coronas=gente.map(p=>sueloVisual(p)+1.78);
    const animal=rect(m,ma,.39,1.31,.931,1.79);
    const destino=carga?rect(places.corral,PI,.75,.568,.568,1.63):rect(places.puesto,PI,.94,.52,.52,2.18);
    const prueba=(p,r=.34,y)=>wall(p,min(.29,r),lab,y)||animal(p,r,y)||destino(p,r,y)||
        gente.some((q,i)=>dist(q,p)<.226+r&&(y===undefined||y<coronas[i]-.06))||
        fijos.some(b=>nearObstacle(p,b,r)&&(y===undefined||y<sueloVisual(b[0])+b[2]));
    return {gente,coronas,prueba,animal,destino,lab,fijos};
}

// Grafo local de visibilidad. Solo propone apoyos alrededor de las dos figuras
// móviles. Nunca modifica las cotas, la calle o los puntos de interacción.
function trazar(A,B,obs,d,carga,ancho=false) {
    const base=carga?places.corral:places.puesto;
    const puntos=[A.p,B.p];
    for(const marco of [A,B]){
        const q=offset(marco.p,marco.a,-.43);
        puntos.push(q,offset(q,marco.a+PI*.5,.34),offset(q,marco.a-PI*.5,.34));
    }
    const cajas=[[d.m,d.ma,.39,1.31,.931],[base,PI,carga?.75:.94,carga?.568:.52,carga?.568:.52]];
    for(const [p,a,w,f,b] of cajas) {
        for(const s of [-1,1]) {
            for(const z of [-b,f]) {
                const dir=z>0?1:-1;
                for(const [u,v] of (carga&&p===base?[[.808,.305],[.651,.638],[.531,.769],[.093,.79]]:(ancho&&p===base?[[.68,.35],[.53,.54],[.14,.694]]:[[.60,.26],[.4,.51],[.04,.66]]))) {
                    puntos.push(offset(offset(p,a,z+v*dir),a+PI*.5,s*(w+u)));
                }
            }
        }
    }
    for(const q of obs.gente) {
        if(dist(A.p,q)+dist(B.p,q)>dist(A.p,B.p)+3.6)continue;
        for(let i=0;i<6;i++)puntos.push(offset(q,PI*i/3,ancho?.95:.88));
    }
    if(ancho)for(const p of obs.gente){
        if(dist(A.p,p)+dist(B.p,p)>dist(A.p,B.p)+3.6)continue;
        for(let l=0;l<8;l++)puntos.push(offset(p,PI*(l+.5)/4,1.125));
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
                const libre=radio(q,margen);
                if(obs.prueba(q,libre))return false;
                if(carga&&obs.destino(q,min(.674,libre+.248)))return false;
                if(obs.gente.some(b=>dist(b,q)<min(ancho?.864:.663,(ancho?.395:.333)+libre)))return false;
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
        for(let i=1;i<=n;i++)agregar(p,prev+da*i/n,.365+.103*abs(da)/n);
    };
    const ruta=geometria.puntos;
    for(let i=1;i<ruta.length;i++) {
        const p=ruta[i-1],q=ruta[i],d=dist(p,q);
        if(d<.05)continue;
        const rumbo=bearing(p,q),n=Math.ceil(d/.428);
        if(i===1||abs(angle(rumbo-apoyo.at(-1).a))>1.14)girar(p,rumbo);
        for(let j=1;j<=n;j++)agregar(lerp(p,q,j/n),rumbo,max(.496,d/n/.774));
    }
    girar(B.p,B.a);
    agregar(B.p,B.a,.474);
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
            const vuelo=sat((u-.117)/.766);
            const otro=huellas[i+1][k],v=curva(vuelo),q=lerp(h.p,otro.p,v);
            const x=q[0]-estado.p[0],n=q[1]-estado.p[1];
            const alza=h===otro?0:sin(PI*vuelo)**2*min(.085,.044+.043*dist(h.p,otro.p));
            return [ca*x-sa*n,-sa*x-ca*n,alza,estado.a-angulo(h.a,otro.a,v)];
        });
        estado.vaiven=(i%2===0?1:-1)*sin(u*PI);
        estado.bote=(giro?.012:.024)*sin(u*PI)**2;
        estado.tension=-.019*sin(u*PI)**2+.020*estado.vaiven;
        return estado;
    }};
}

function encuadre(marcha,A,B,obs,aspecto,quieta,cargando,lado,d) {
    const distancia=max(2.40,1.39/max(.35,aspecto));
    const objetivo=(pose,alcance)=>offset(pose.p,pose.a,.52*alcance);
    const tramos=[],fijos=[],puesto=places.puesto,carro=places.corral;
    const poner=(p,z,r,base=-Infinity)=>fijos.push({p,z,r,base});
    for(let i=0;i<obs.gente.length;i++)poner(obs.gente[i],obs.coronas[i],.24);
    const piso=sueloVisual(d.m),local=(x,z)=>offset(offset(d.m,d.ma,z),d.ma+PI*.5,x);
    for(const z of [-.54,-.22,.13,.42])poner(local(0,z),piso+1.495,.391);
    poner(local(0,.655),piso+1.615,.238);
    poner(local(0,.964),piso+1.69,.184,piso+1.081);
    poner(local(0,1.172),piso+1.464,.161,piso+1.055);
    poner(local(0,.872),piso+1.899,.181,piso+1.539);
    const otro=lado<0?'S2':'S1';
    if(d.s.sacos[otro]==='mula')for(const z of [-.105,.193])poner(local(-lado*.441,z),piso+1.561,.159,piso+.99);
    const mesa=sueloVisual(puesto),tabla=sueloVisual(carro);
    for(const s of [-1,1]){
        poner([puesto[0]+s*.30,puesto[1]+.451],mesa+2.142,.067);
        for(const z of [-.47,.47])poner([carro[0]+s*.687,carro[1]+z],tabla+1.488,.066);
        for(const z of [-.213,.21])poner([carro[0]+s*.689,carro[1]+z],tabla+1.424,.112,tabla+1.299);
    }
    if(d.s.sacos[otro]==='corral')poner([carro[0]+lado*.257,carro[1]-.26],tabla+1.148,.174);
    const n=max(25,Math.ceil(marcha.duracion*7));
    for(let j=0;j<=n;j++){
        const f=j/n,q=marcha.muestreo(marcha.duracion*f);
        const punta=j===0||j===n;
        const r=j===0?A.fondo:j===n?B.fondo:.399;
        const alto=!cargando?fase(f*marcha.duracion,marcha.duracion-1.61,marcha.duracion-.827):0;
        const p=objetivo(q,r),s=offset(q.p,q.a,r);
        const b=sueloVisual(q.p),h=b+.993;
        const z=punta?(j===0&&cargando?tabla+.914:j===n&&!cargando?mesa+1.16:piso+1.228):
            b+1.072+.229*alto;
        const puntos=[];
        for(const {p:o,r:radio,z:y,base} of fijos){
            const x=o[0]-s[0],norte=o[1]-s[1];
            if(x*x+norte*norte>(distancia+.79)**2||y<z-.1)continue;
            puntos.push({x,y:norte,z:y,base,radio});
        }
        tramos.push({p,s,h,z,puntos,seno:sin(q.a),coseno:cos(q.a),f:curva(f),k:punta?4:1});
    }
    // Proyección de las distancias a los cuerpos, animal y soportes del puesto
    // en el segmento saco-lente. Un ligero margen contempla el vaivén del pie.
    const opciones=[],giro=min(.514,marcha.duracion*.115);
    const alturas=quieta?[1.43,1.74,2.046]:[.86,1.04,1.26,1.48,1.73];
    const barrido=quieta?[0,-giro,giro]:[0,-.52,.52,-1.04,1.04,-1.57,1.57,-2.09,2.09,-2.46,2.46].filter(g=>1.5*abs(g)<1.07*marcha.duracion);
    for(const g of barrido){
        for(const q of tramos){
            q.avance=sin(g*q.f);
            q.fondo=cos(g*q.f);
        }
        for(let i=0;i<40;i++){
            const a=i*PI/20,sa=sin(a),ca=cos(a);
            const costes=alturas.map(alza=>quieta?.45*abs(g)+.5*abs(alza-1.46):.21*abs(g)+2.5*abs(alza-.98));
            for(const q of tramos){
                const sx=sa*q.fondo+ca*q.avance,sy=ca*q.fondo-sa*q.avance;
                const f=sx*q.seno+sy*q.coseno,lateral=abs(sx*q.coseno-sy*q.seno);
                // Nunca elegir que el centro del pecho barra el punto de mira.
                // La cara y el jubón ocupan más ancho al inclinarse.
                let t=.019*(1-lateral)+max(0,-f-.82)*56;
                // El costado del carro sube con la rueda. Mirando por la otra
                // carga se pierde la primera palancada incluso si se ve al actor.
                if(cargando&&q.f===0){
                    const abierto=sx*lado,oblicuo=sy*q.coseno+sx*q.seno;
                    // Desde la diagonal exterior el travesaño también queda
                    // entre el objetivo y la boca del saco al tomarlo.
                    t+=quieta?max(0,abierto-.62)*3.2:
                        max(0,abierto-.54)*3.2+max(0,oblicuo+.35)*4+
                        max(0,-abierto-.44)*max(0,oblicuo+.18)*35;
                }
                if(q.k>1)t+=.27*(1-lateral)+.16*max(0,-f);
                const x=q.p[0]+sx*distancia-q.s[0],y=q.p[1]+sy*distancia-q.s[1];
                const l=1/(x*x+y*y),raiz=Math.sqrt(l);
                for(const o of q.puntos){
                    const u=(o.x*x+o.y*y)*l;
                    if(u<.015||u>1.05)continue;
                    const hueco=o.radio+.107-abs(o.x*y-o.y*x)*raiz;
                    if(hueco<=0)continue;
                    for(let k=0;k<alturas.length;k++){
                        const altura=q.z+(q.h+alturas[k]-q.z)*u;
                        const e=min(hueco,o.z+.103-altura,altura-o.base+.103);
                        if(e>0)costes[k]+=e*e*43*q.k;
                    }
                }
                for(let k=0;k<alturas.length;k++){
                    if(!cargando&&abs(q.s[0]+x-puesto[0])<1.005&&abs(q.s[1]+y-puesto[1])<.648&&q.h+alturas[k]<mesa+2.40)costes[k]+=10;
                    const u=((cargando?tabla+1.581:mesa+2.02)-q.z)/(q.h+alturas[k]-q.z);
                    const origen=cargando?carro:puesto;
                    // Incluir el faldón del toldo y el radio del saco en los bordes.
                    const cubierto=u>0&&u<1&&abs(q.s[0]+x*u-origen[0])<(cargando?.751:quieta?1.16:.977)&&
                        abs(q.s[1]+y*u-origen[1])<(cargando?.092:quieta?.715:.565);
                    costes[k]+=(t+(cubierto?(cargando?2:quieta?26:4):0))*q.k;
                }
            }
            for(let k=0;k<alturas.length;k++)opciones.push({a,g,alza:alturas[k],mal:costes[k]});
        }
    }
    opciones.sort((a,b)=>a.mal-b.mal);
    // Buscar primero una lente que no necesite acercarse para esquivar la
    // piedra. Si una esquina corta el segmento, ensayarla antes que el resto
    // al evaluar las demás alternativas, sin descartar el costado contrario.
    const comprobacion=[tramos[n],tramos[0]];
    for(let i=1;i<22;i++)comprobacion.push(tramos[Math.round(n*i/22)]);
    let elegido=opciones[0],precio=Infinity,critica;
    for(const o of opciones){
        let coste=o.mal;
        if(coste>=precio)break;
        const previa=critica;
        for(let i=previa?-1:0;i<comprobacion.length;i++){
            const q=i<0?previa:comprobacion[i];
            if(i>=0&&q===previa)continue;
            const p=offset(q.p,o.a+o.g*q.f,distancia);
            const u=cameraRay(q.p,q.h,p,q.h+o.alza,obs.lab,obs.fijos);
            if(u<1){
                coste+=350+874*(1-u);
                critica=q;
                if(coste>=precio)break;
            }
        }
        if(coste<precio){elegido=o;precio=coste}
    }
    const {a,g,alza}=elegido;
    const filmar=(cam,estado,f,r)=>{
        const p=objetivo(estado,r),y=sueloVisual(estado.p)+.993;
        const ideal=offset(p,a+g*curva(f),distancia);
        const t=cameraRay(p,y,ideal,y+alza,obs.lab,obs.fijos);
        cam.position.copy(mundo(lerp(p,ideal,t),y+alza*t));
        cam.lookAt(mundo(p,y));cam.updateMatrixWorld(true);
    };
    filmar.info={a,g,alza,precio};return filmar;
}

// Plano inmóvil de la maniobra previa. La cámara comprueba los dos extremos
// del recorrido y la línea a la cabeza. No presupone un lado libre de calle.
function abrirPlano(inicial,paso,obs,aspecto){
    const {m,ma,lab}=inicial;
    const q=paso.destino,c=offset(lerp(m,q,.5),ma,.178);
    const y=sueloVisual(c)+1.085;
    const l=max(3.43,2.25/max(.36,aspecto));
    const puntos=[];
    for(const a of [m,q]){
        puntos.push([a,sueloVisual(a)+1.04],[offset(a,ma,1.08),sueloVisual(a)+1.73],
            [offset(a,ma,-.63),sueloVisual(a)+1.18]);
    }
    let costo=Infinity,e;
    for(let i=0;i<24;i++){
        const dir=ma+PI*i/12;
        const ideal=offset(c,dir,l);
        const t=cameraRay(c,y,ideal,y+1.246,lab,obs.fijos);
        const pos=lerp(c,ideal,t),h=y+1.246*t;
        let s=abs(cos(dir-ma))+.7*abs(angle(dir-(inicial.yaw+PI)))+160*(1-t);
        if(wall(pos,.19,lab,h))s+=200;
        for(const [p,z] of puntos){
            if(cameraRay(p,z,pos,h,lab,obs.fijos)<.99)s+=18;
            for(let u=.16;u<1;u+=.12){
                const k=lerp(p,pos,u);
                if(obs.destino(k,.14,mezcla(z,h,u))||obs.gente.some(r=>dist(r,k)<.28)){
                    s+=3;break;
                }
            }
        }
        if(s<costo){e=mundo(pos,h);costo=s}
    }
    const meta=mundo(c,y);
    return cam=>{cam.position.copy(e);cam.lookAt(meta);cam.updateMatrixWorld(true)};
}

/** Llamar a actualizar(t) después de colocar los actores y antes de renderizar.
 * La selección acepta S1 y S2. liberar() es idempotente y admite cancelación.
 */
export function iniciarPorte(stage,world,idSaco,cargando) {
    const numero=Number(String(idSaco).replace(/^S/i,''));
    if(numero!==1&&numero!==2)throw new Error('El porte requiere S1 o S2');
    const {scene,cam,nodes,shadows,labels}=stage,inicial=world.data,k='S'+numero;
    let d=inicial;
    const lado=numero===1?-1:1,base=cargando?'corral':'puesto',titulo='Saco '+numero;
    const instantanea={...d.s.sacos};
    const animal=nodes.mula,mesa=nodes[base],punto=places[base];
    const originalA=(cargando?mesa:animal).getObjectByName(titulo);
    const originalB=(cargando?animal:mesa).getObjectByName(titulo);
    const originalMula=animal.getObjectByName(titulo);
    const pesos=['S1','S2'].map(n=>Number(instantanea[n]==='mula'));
    const gBase=suelo(punto,PI);
    // Stage actualiza la guiñada sobre los ángulos de Euler existentes. Guardar
    // los tres, pues al descomponer un cuaternión con 180° de guiñada cambian
    // los otros dos y la siguiente actualización puede invertir el puesto.
    const estadoObjeto=o=>({p:o.position.clone(),r:o.rotation.clone(),visible:o.visible});
    const restaurar=(o,e)=>{o.position.copy(e.p);o.rotation.copy(e.r);o.visible=e.visible};
    const anteriores=[cam,mesa,animal,originalA,originalB,nodes.elvira,shadows?.elvira,shadows?.mula,stage.marker,...(stage.cord??[])].filter(Boolean).map(o=>[o,estadoObjeto(o)]);
    const etiquetas=Object.values(labels??{}).map(l=>[l,l.hidden]);
    const abiertos=d.s.intrusion||d.s.permiso||d.s.pacto||d.s.reparacionTardia;
    const dibujarBase=()=>{
        raiz(mesa,punto,PI);
        mesa.userData.animate(d.t,0,cargando?Object.values(instantanea).filter(x=>x==='corral').length:world.state.pan,abiertos,gBase,instantanea);
    };
    const dibujarAnimal=(delta,peso,p=d.m,paso)=>{
        const gMula=suelo(p,d.ma);
        raiz(animal,p,d.ma);
        pesos[numero-1]=peso;
        animal.userData.animate(d.t+delta,0,world.state.carga,d.s.ramal,gMula,instantanea,pesos,paso);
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
    const colocar=p=>{
        d=p===inicial.m?inicial:{...inicial,m:p};
        dibujarAnimal(0,cargando?0:1);
        const obs=obstaculos({data:d,fixed:world.fixed,pos:world.pos,state:world.state},cargando);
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
        let geometria=trazar(A,B,obs,d,cargando);
        if(!cargando&&geometria.margen<.46){
            const marcha=caminar(geometria,A,B);
            if(!cederPaso(stage,world,marcha,1.87,3.59+marcha.duracion)||geometria.puntos.some(p=>obs.gente.some(b=>b!==world.pos.fila0&&dist(b,p)<.77))){
                const ancha=trazar(A,B,obs,d,false,true);
                if(ancha.margen)geometria=ancha;
            }
        }
        return {obs,A,B,geometria};
    };
    const plan=colocar(inicial.m);
    const libre=c=>cargando?c.B.fondo===.488&&!c.obs.prueba(c.B.p,.246)&&abs(sueloVisual(c.B.p)-sueloVisual(d.m))<.293:c.A.fondo===.488&&abs(sueloVisual(c.A.p)-sueloVisual(d.m))<.293&&dist(c.B.p,d.m)>1.49&&
        c.obs.gente.every(p=>dist(p,c.A.p)>.76);
    const estrecho=(cargando&&dist(inicial.m,punto)<2.06)||plan.geometria.margen<.328||!libre(plan);
    const apartado=(!plan.geometria.margen||estrecho)?apartarMula(world,cargando,lado,q=>{
        const c=colocar(q);
        return c.geometria.margen>=.328&&libre(c)?c:null;
    }):null;
    // Si la calle no permite el paso, conservar la situación del guardado.
    const {A,B,obs,geometria}=apartado?.ajuste??(d===inicial?plan:colocar(inicial.m));
    const marcha=caminar(geometria,A,B);
    const rodada=encuadre(marcha,A,B,obs,cam.aspect,stage.opt?.gentle,cargando,lado,d);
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
    const toma=.69,levantar=.932,salida=1.87,llegada=salida+marcha.duracion,deja=llegada+.97,duracion=deja+.75;
    let liberado=false;
    const objetivos=[V(),V()];
    const rayo=new T.Raycaster(),puntoPalma=V(),desde=V(),hacia=V();
    const marcas={toma,levantar,salida,llegada,deja,pisadas:marcha.pisadas.map((t,i,v)=>t+salida-.117*(t-(v[i-1]??0)))};
    const cesion=cargando?null:cederPaso(stage,world,marcha,salida,duracion);
    const planoPrevio=apartado&&abrirPlano(inicial,apartado,obs,cam.aspect);
    const preparar=apartado?.duracion??0;
    if(apartado){
        marcas.cascos=[];
        for(let i=0;i<apartado.trancos;i++)for(const f of [.33,.665,1]){
            // Inversa de u²(3−2u). Dos cascos apoyan casi juntos en el medio.
            const u=(i+f)/apartado.trancos;
            marcas.cascos.push(-preparar*(.5+sin(Math.asin(1-2*u)/3)));
        }
    }
    const inspeccion={camara:rodada.info,apartado,cesion,actor,saco,objetivos,marcas,ruta:geometria.puntos,margen:geometria.margen};
    function actualizar(t) {
        if(liberado)return;
        if(apartado&&t<0){
            const u=curva(1+t/preparar),pos=lerp(inicial.m,d.m,u);
            if(stage.marker)stage.marker.visible=false;
            for(const l of Object.values(labels??{}))l.hidden=true;
            for(const n of stage.cord??[])n.visible=false;
            for(const n of pasajeros)n.visible=false;
            if(sombra)sombra.visible=false;
            actor.visible=saco.visible=false;
            mesa.visible=animal.visible=true;
            dibujarBase();dibujarAnimal(t,cargando?0:1,pos,{x:apartado.x,z:apartado.z,u});
            if(shadows?.mula)apoyar(shadows.mula,animal,suelo(pos,d.ma));
            planoPrevio(cam);return;
        }
        actor.visible=saco.visible=true;
        t=max(0,min(duracion,t));
        const u=fase(t,levantar,salida), v=fase(t,llegada,deja);
        const cerrar=fase(t,.06,toma)*(1-fase(t,deja+.044,duracion-.03));
        const pose=marcha.muestreo(t-salida);
        cesion?.mostrar(t);
        const peso=cargando?fase(t,deja-.227,deja+.065):1-fase(t,levantar,levantar+.17);
        const aire=u-v, sostener=fase(t,toma-.026,toma+.108)*(1-fase(t,deja-.18,deja+.047));
        const recoge=fase(t,0,toma-.04)*(1-u), deposita=v*(1-fase(t,deja+.12,duracion));
        const baja=cargando?recoge:0, alto=cargando?deposita:recoge,media=cargando?0:deposita;
        // La cadera inicia el alzado. La presa apoya unos milímetros más
        // mientras los dedos aseguran la arpillera y el torso toma tensión.
        const empuje=fase(t,levantar-.107,levantar)*(1-fase(t,levantar+.093,levantar+.347));
        const flexion=.153*baja+0.021*media+.031*alto+.042*sostener-pose.bote-.0056*empuje;
        const inclina=.054+.757*baja+0.175*media+.12*alto+.035*sostener+
            aire*(.013+pose.tension+.009*sin(2.03*t)
                -.045*fase(t,levantar+.218,salida)*(1-fase(t,salida,salida+.557))
                -.027*(cargando?0:fase(t,llegada-1.42,llegada-.55)));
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
        // E puede detener a la mula a mitad de una zancada. Sustituir siempre
        // las cuatro huellas de marcha por las de los cascos recién apoyados.
        if(shadows?.mula)apoyar(shadows.mula,animal,suelo(d.m,d.ma));
        originalA.visible=originalB.visible=false;
        const ancla=aspecto(t<salida?originalA:originalB);
        // Desde el último paso de aproximación, separar el saco del
        // pecho y alzarlo lo suficiente para dejar libre el canto de la mesa.
        const sobreTablero=cargando?0:fase(t,llegada-1.61,llegada-.827);
        const posicion=offset(pose.p,pose.a,.399+.022*sobreTablero);
        const porte=mundo(posicion,actor.position.y+.832+pose.bote+.004*sin(10*t)+.229*sobreTablero);
        const lateral=offset(posicion,pose.a+PI*.5,.019*pose.vaiven);
        porte.x=lateral[0];porte.z=-lateral[1];
        const or=Q().setFromAxisAngle(Y,PI-pose.a).multiply(Q().setFromEuler(new T.Euler(-.066,.018*pose.vaiven,.036*pose.vaiven)));
        const desliza=t<salida?fase(t,levantar+.183,salida):1-fase(t,llegada,deja-.19);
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
        if(!cargando&&t>deja){
            // Abrir los dedos sobre la tabla antes de bajar los brazos.
            const soltar=sin(PI*cerrar);
            for(const q of objetivos){
               q.y+=0.175*soltar;
               q.x-=0.065*sin(pose.a)*soltar;
               q.z+=0.065*cos(pose.a)*soltar;
            }
        }
        const desnivel=min(.49,max(0,actor.position.y+.925-min(objetivos[0].y,objetivos[1].y)))*(cargando?v:1-u)*cerrar;
        const gesto={tiempo:t,desdeCarro:cargando&&t<salida,suelo:terreno,huellas:pose.huellas,objetivos,cerrar,
            flexion:flexion+.641*desnivel,inclina:inclina+1.12*desnivel,contrapeso:.033*baja,
            vaiven:pose.vaiven,mirada:-.105*cerrar+.05*aire
                -.071*aire*fase(t,llegada-1.42,llegada-.55)+.016*aire*pose.vaiven};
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
        rodada(cam,pose,max(0,(t-salida)/marcha.duracion),mezcla(t<salida?A.fondo:B.fondo,.392,desliza));
        inspeccion.cerrar=cerrar;inspeccion.peso=peso;
    }
    function liberar(){
        if(liberado)return;
        liberado=true;
        cesion?.mostrar(0);
        actor.removeFromParent();saco.removeFromParent();
        actor.traverse(o=>{if(o.isMesh)o.geometry.dispose()});
        if(sombra){sombra.removeFromParent();sombra.geometry.dispose()}
        dibujarBase();dibujarAnimal(0,cargando?0:1,inicial.m);
        if(shadows?.mula)apoyar(shadows.mula,animal,suelo(inicial.m,inicial.ma));
        for(const [o,e] of anteriores)restaurar(o,e);
        for(const [l,hidden] of etiquetas)l.hidden=hidden;
        cam.updateMatrixWorld(true);
    }
    return {duracion,preparar,actualizar,liberar,inspeccion};
}
