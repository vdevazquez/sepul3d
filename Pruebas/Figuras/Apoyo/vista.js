import * as T from 'three';
import * as inicial from 'figuras-previas';
import * as actual from 'figuras-actuales';
import {optica} from './optica.mjs';
import {recorte} from '../recorte.mjs';
import {trazas,vistas,x0,y0,nx,ny,height,eje} from 'recorte';
const $=id=>document.getElementById(id);
const f=(n,d=1)=>n.toFixed(d).replace('.',',');
const z=actual.sueloVisual;
const canvas=document.querySelector('canvas'),escena=new T.Scene();
canvas.addEventListener('webglcontextcreationerror',()=>$('ayuda').hidden=false);
const motor=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
motor.setPixelRatio(Math.min(1.7,devicePixelRatio));
motor.shadowMap.enabled=true;
motor.shadowMap.type=T.PCFShadowMap;
const cam=new T.PerspectiveCamera(42,1,.022,60),vec=(...a)=>new T.Vector3(...a);
escena.background=new T.Color(0xe4ddca);
escena.fog=new T.Fog(0xe4ddca,3.8,11.8);
const sol=new T.DirectionalLight(0xffefd7,2.38);
sol.castShadow=true;
sol.shadow.mapSize.set(1024,1024);
Object.assign(sol.shadow.camera,{left:-2,right:2,top:2,bottom:-2,near:.1,far:16});
sol.shadow.normalBias=.005;sol.shadow.bias=-.00015;sol.shadow.radius=2;
escena.add(new T.HemisphereLight(0xfffcf6,0xc0ad9c,1.66),sol,sol.target);
const g=recorte(T,x0,y0,nx,ny,height);
const suelo=new T.Mesh(g,new T.MeshStandardMaterial({color:0xbba78c,roughness:.98,flatShading:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}));
suelo.receiveShadow=true;
const malla=new T.LineSegments(new T.WireframeGeometry(g),new T.LineBasicMaterial({color:0x64371f,transparent:true,opacity:.18}));
const ruta=new T.Line(new T.BufferGeometry().setFromPoints(eje.map(([x,y])=>vec(x,z([x,y])+.006,-y))),
 new T.LineDashedMaterial({color:0xffe6ae,dashSize:.089,gapSize:.052}));
ruta.computeLineDistances();
escena.add(suelo,malla,ruta);
const color={apoyo:0x006148,vuelo:0xe49907,mueve:0xb32214};
function marca(padre) {
    const a=48;
    const g=new T.BufferGeometry(),indices=[];
    for(let i=0;i<a*2;i+=2)indices.push(i,i+1,i+2,i+1,i+3,i+2);
    g.setAttribute('position',new T.BufferAttribute(new Float32Array((a+1)*6),3));
    g.setIndex(indices);
    const m=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));
    m.frustumCulled=false;
    padre.add(m);
    return (matriz,tono,ancho=.013)=>{
        m.visible=!!matriz;
        if(!matriz)return;
        for(let i=0;i<=a;i++)for(let j=0;j<2;j++){
            const t=2*Math.PI*i/a,r=j*ancho;
            const p=vec((.083+r)*Math.sin(t),0,(.160+r)*Math.cos(t)-.046).applyMatrix4(matriz);
            g.attributes.position.setXYZ(2*i+j,p.x,z([p.x,-p.z])+.007,p.z);
        }
        m.material.color.setHex(tono);
        g.attributes.position.needsUpdate=true;
    };
}
let eleccion,cuadro=-1,ancho,alto,movil,orbita,inclinacion,distancia,entero=false,reproduce=false,tick,dedo;
const lados=[inicial,actual].map((api,i)=>{
    const grupo=new T.Group();
    escena.add(grupo);
    return {api,grupo,id:i?'b':'a',marcas:[0,1].map(()=>[marca(grupo),marca(grupo)])};
});
function limpiar(lado) {
    const {grupo,api,actor}=lado;
    if(actor){
        grupo.remove(actor);
        actor.traverse(o=>o.geometry?.dispose());
    }
    const nuevo=lado.actor=api.persona('elvira');
    nuevo.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});
    lado.pantorrillas=[];
    nuevo.traverse(o=>{if(o.name==='Pierna y caña')lado.pantorrillas.push(o)});
    grupo.add(nuevo);lado.pies=null;
}
function ubicar(lado,q){
    const o=lado.actor,{t,v,p:[x,y],a}=q,altura=lado.api.sueloVisual;
    const h=altura([x,y]),sa=Math.sin(a),ca=Math.cos(a);
    o.position.set(x,h,-y);o.rotation.y=-a;
    o.userData.animate(t,v,0,false,(u,w)=>altura([x+ca*u-sa*w,y-sa*u-ca*w])-h);
    o.updateMatrixWorld(true);
    lado.previo=lado.pies;
    lado.pies=o.userData.apoyos.map((pie,j)=>{
        const m=pie.matrixWorld.clone(),p=vec().setFromMatrixPosition(m);
        const rot=pie.getWorldQuaternion(new T.Quaternion());
        const contacto=pie.userData.vuelo<=1e-6;
        const h=vec(0,.087,0).applyMatrix4(m).distanceTo(vec(0,-.401,0).applyMatrix4(lado.pantorrillas[j].matrixWorld))*1000;
        const ant=lado.previo?.[j];
        const d=contacto&&ant?.contacto?p.distanceTo(ant.p)*1000:0;
        const ang=ant?rot.angleTo(ant.rot)*180/Math.PI:0;
        return {p,m,rot,contacto,d,ang,h};
    });
}
function rotular(lado) {
    const {pies,previo,id}=lado;
    const estado=pies.map((p,j)=>{
        const salto=p.d>.5;
        lado.marcas[j][0](p.m,salto?color.mueve:p.contacto?color.apoyo:color.vuelo);
        lado.marcas[j][1](salto?previo[j].m:null,color.mueve,.005);
        return (j?'Der. ':'Izq. ')+(p.contacto?'apoyo':'vuelo');
    });
    const desliz=Math.max(...pies.map(p=>p.d)),angulo=Math.max(...pies.map(p=>p.ang)),error=Math.max(...pies.map(p=>p.h));
    lado.datos={desliz,angulo,error,estado};
    $(id).innerHTML='<strong class="'+(desliz>.5?'mal':'')+'">Deslizamiento '+f(desliz)+' mm</strong><br>'+
        '<span class="estado">'+estado.join(' · ')+'<br></span>Giro '+f(angulo)+'° · Desfase de tobillo '+f(error)+' mm';
}
function ir(i) {
    i=Math.max(eleccion.inicio,Math.min(eleccion.fin,i));
    const pasos=trazas[eleccion.caso],q=pasos[i];
    if(i<cuadro)cuadro=-1;
    for(const lado of lados) {
        if(cuadro<0)limpiar(lado);
        for(let n=cuadro+1;n<=i;n++)ubicar(lado,pasos[n]);
        rotular(lado);
    }
    cuadro=i;
    $('rango').value=i;
    $('cuadro').textContent='Cuadro '+i;
    $('datos').textContent='Eje '+f(q.m,2)+' m · Pendiente '+f(q.s)+' % · '+f(q.v,2)+' m/s · '+f(q.t,3)+' s';
    pintar();
}
function pintar(){
    const paso=trazas[eleccion.caso][cuadro],{p:[x,y]}=paso;
    const {base,foco:centro}=optica(eleccion,movil,entero);
    const foco=vec(x,z([x,y])+centro,-y);
    cam.aspect=movil?ancho/(alto*.5):ancho*.5/alto;
    const radio=distancia*base*Math.max(1,.83/cam.aspect);
    const ox=Math.cos(inclinacion)*Math.sin(orbita),oz=Math.cos(inclinacion)*Math.cos(orbita);
    cam.position.copy(foco).addScaledVector(vec(ox,Math.sin(inclinacion),oz),radio);
    // El terreno se mantiene. Al girar la vista hacia la ladera alta,
    // elevar solo el ojo de inspección para que quede sobre la superficie.
    cam.position.y=Math.max(cam.position.y,z([cam.position.x,-cam.position.z])+.13);
    cam.lookAt(foco);cam.updateProjectionMatrix();
    sol.position.copy(foco).add(vec(2.1,5.6,-2.36));
    sol.target.position.copy(foco);
    motor.setScissorTest(true);
    for(let i=0;i<2;i++){
        const w=movil?ancho:ancho/2,h=movil?alto/2:alto;
        const u=movil?0:w*i,v=movil?h*(1-i):0;
        motor.setScissor(u,v,w,h);motor.setViewport(u,v,w,h);
        for(let j=0;j<2;j++)lados[j].grupo.visible=i===j;
        motor.render(escena,cam);
    }
}
function ajustar(){
    ancho=canvas.clientWidth;alto=canvas.clientHeight;movil=ancho<=740;
    motor.setSize(ancho,alto,false);
    if(eleccion)pintar();
}
function pausa(activo=false){
    reproduce=activo;
    $('pausa').textContent=activo?'Pausar':'Avanzar ×⅓';
    $('pausa').setAttribute('aria-pressed',String(activo));
    tick=performance.now();
}
function paso(delta) {
    pausa();ir(cuadro+delta);
}
function animar(t) {
    requestAnimationFrame(animar);
    if(!reproduce||t-tick<50)return;
    const n=Math.max(1,Math.floor((t-tick)/50));
    tick=Math.max(tick+n*50,t-50);
    ir(cuadro===eleccion.fin?eleccion.inicio:cuadro+Math.min(3,n));
}
function abrir(id,i) {
    pausa();cuadro=-1;
    eleccion=vistas.find(v=>v.id===id);
    $('caso').value=id;
    $('planos').classList.toggle('giro',id==='giro');
    $('explica').textContent=eleccion.explica;
    $('rango').min=eleccion.inicio;
    $('rango').max=eleccion.fin;
    distancia=1;
    ({orbita,inclinacion}=optica(eleccion));
    ir(i??eleccion.i);
}
for(const v of vistas)$('caso').add(new Option(v.nombre,v.id));
$('caso').onchange=e=>abrir(e.target.value);
$('pausa').onclick=()=>pausa(!reproduce);
$('menos').onclick=()=>paso(-1);
$('mas').onclick=()=>paso(1);
$('cuerpo').onclick=()=>{
    entero=!entero;
    $('cuerpo').textContent=entero?'Ver pies':'Ver cuerpo';
    distancia=1;pintar();
};
$('inicio').onclick=()=>abrir(eleccion.id);
$('rango').oninput=e=>{pausa();ir(+e.target.value)};
addEventListener('keydown',e=>{
    if(e.target.matches('select,input')||e.ctrlKey||e.altKey||e.metaKey)return;
    if(e.code==='Space'){pausa(!reproduce);e.preventDefault()}
    if(e.code==='ArrowRight'){paso(1);e.preventDefault()}
    if(e.code==='ArrowLeft'){paso(-1);e.preventDefault()}
});
canvas.addEventListener('pointerdown',e=>{dedo={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId)});
canvas.addEventListener('pointermove',e=>{
    if(!dedo)return;
    orbita+=(dedo.x-e.clientX)*.009;
    inclinacion=Math.min(1.46,Math.max(-.04,inclinacion+(e.clientY-dedo.y)*.006));
    dedo={x:e.clientX,y:e.clientY};
    pintar();
});
canvas.onpointerup=canvas.onlostpointercapture=canvas.onpointercancel=()=>{dedo=null};
canvas.addEventListener('wheel',e=>{
    distancia=Math.min(2.45,Math.max(.49,distancia*Math.exp(e.deltaY*.001)));
    e.preventDefault();pintar();
},{passive:false});
window.prueba=(id,i)=>{abrir(id,i);return lados.map(q=>q.datos)};
window.avanzar=i=>{pausa();ir(Math.round(i));return window.lectura()};
window.lectura=()=>({id:eleccion.id,i:cuadro,planos:lados.map(q=>q.datos)});
new ResizeObserver(ajustar).observe(canvas);
const params=new URLSearchParams(location.search);
const inicio=vistas.find(v=>v.id===params.get('caso'))||vistas[0];
ajustar();abrir(inicio.id,/^\d+$/.test(params.get('cuadro'))?+params.get('cuadro'):inicio.i);
requestAnimationFrame(animar);
