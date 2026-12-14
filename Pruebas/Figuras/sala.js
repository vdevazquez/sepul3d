import * as T from 'three';
import {perfil} from './perfil.js';
import {persona,mula,objeto} from '../../PrototipoWeb/figuras.js';
const $=id=>document.getElementById(id);
const lista=[
 ['elvira','Elvira, arriera','Frente en reposo, perfil en marcha y espalda con el brazo del ramal. Altura en reposo de 1,68 m.',3.1,1.71,.105],
 ['reparto','Los dos sacos','Elvira, Inés, Domingo, Sancha, Martín, Yúsuf, Sol y Lope. Personajes ficticios del año 1300.',7.5,1.82,.094],
 ['mula','Dos marcas del horno','La misma mula con la cubierta vieja y con los dos sacos. Se distinguen las marcas de la garantía.',5.3,1.94,.13],
 ['corral','La lona de Martín','El carro antes y después de apartar la lona. Los dos sacos se pueden retirar por separado.',4,1.70,.191],
 ['puesto','El pan de Inés','El puesto muestra la cuenta de ocho. Se comparan las catorce hogazas de la queja pública con las tres del silencio.',4.2,2.25,.134],
 ['cuenta','Las seis muescas','La tabla de Domingo y las tres ovejas de Sancha. La forma del aro retirado sigue pendiente de revisión.',3.9,1.58,.19],
 ['horno','El horno','Decorado independiente del relato. No corresponde a un edificio localizado en la villa.',4.2,2.57,.204],
 ['molino','El molino de Coloma','Decorado independiente del relato. El molino está parado y la reparación precede al viaje.',4.2,2.57,.204],
 ['marcha','La marcha','Cinco fases del mismo paso a 1,65 m/s. La prueba de contacto sobre el terreno figura en medidas.json.',5.1,1.73,.077],
 ['carrera','La carrera','Cinco fases a 4,2 m/s. La saya sigue el giro de las piernas mediante secciones deformables.',5.9,1.73,.077],
 ['ascenso','Subida El Salvador','Ascenso a 1,15 m/s sobre la malla de 0,50 m. El círculo indica el apoyo. Los peldaños y descansillos siguen sin medir.',3.1,1.83,.24],
 ['descenso','El Salvador de bajada','Descenso a 1,36 m/s. La pendiente se calcula sobre un metro del eje OSM. Falta contrastar los peldaños en campo.',3.1,1.98,.24],
 ['curva','Curva hacia el Azogue','Giro de Barbacana a Santos Justo y Pastor a 1,65 m/s. La línea sigue el eje OSM. El círculo acompaña el pie de apoyo.',3.1,1.83,.30]
];
const canvas=document.querySelector('canvas'), panel=document.querySelector('main');
canvas.addEventListener('webglcontextcreationerror',()=>{$('mensaje').hidden=false});
const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(1.75,devicePixelRatio));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
const escena=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.05,110);
const luz=new T.DirectionalLight(0xffe6c6,2.08), cielo=new T.HemisphereLight(0xe8f5ff,0xdac1a0,1.94);
const rebote=new T.DirectionalLight(0xfff0cc,1.04);
luz.position.set(-4.3,7,-4);luz.castShadow=true;
rebote.position.set(1,2,4);
luz.shadow.mapSize.set(2048,2048);luz.shadow.normalBias=.003;luz.shadow.bias=-.0002;
const suelo=new T.Mesh(new T.PlaneGeometry(90,90),new T.MeshStandardMaterial({color:0xc2ad8d}));
suelo.rotation.x=-Math.PI*.5;suelo.receiveShadow=true;
escena.background=new T.Color(0xe6dfd0);escena.fog=new T.Fog(0xe6dfd0,5,11);
const grupo=new T.Group();
escena.add(luz,cielo,rebote,suelo,grupo);
const gente=['elvira','ines','domingo','sancha','martin','yusuf','sol','lope'];
let fragmento=null,terminado=false,figuras=[],indice=0,giro=0,elevacion=.1,zoom=1,pausa=matchMedia('(prefers-reduced-motion: reduce)').matches,fria=false;
let reloj=0,antes=performance.now(),drag=null;
const contacto=new T.MeshBasicMaterial({transparent:true,opacity:.32,depthWrite:false});
const c=document.createElement('canvas');c.width=c.height=64;
const ctx=c.getContext('2d'),g=ctx.createRadialGradient(32,32,1,32,32,32);
g.addColorStop(0,'#2d1f13');g.addColorStop(1,'#2d1f1300');
ctx.fillStyle=g;ctx.fillRect(0,0,64,64);contacto.map=new T.CanvasTexture(c);
function poner(id,x,z,a,dt=0,v=0,n=2,activo=false) {
    const o=id==='mula'?mula():gente.includes(id)?persona(id):objeto(id);
    o.position.set(x,0,z);o.rotation.y=a;
    grupo.add(o);
    const r=id==='mula'?1.43:id==='puesto'||id==='carro'?2.4:gente.includes(id)?.88:1.12;
    const sombra=new T.Mesh(new T.PlaneGeometry(r,id==='mula'?2.3:r).rotateX(-Math.PI*.5),contacto);
    sombra.position.set(x,.004,z);sombra.rotation.y=a;grupo.add(sombra);
    for(let i=1;i<=Math.ceil(dt*60);i++) o.userData.animate(i*dt/Math.ceil(dt*60),v,n,activo);
    o.userData.animate(dt,v,n,activo);
    figuras.push({o,dt,v,n,activo});
}
function mostrar(n) {
    grupo.traverse(o=>{
        if(o.geometry)o.geometry.dispose();
        if(o.material&&o.material!==contacto&&!o.material.vertexColors)o.material.dispose();
    });
    grupo.clear();figuras=[];reloj=0;
    indice=(n+lista.length)%lista.length;
    const [id,titulo,detalle,,,angulo]=lista[indice];
    $('caso').value=id;
    $('titulo').textContent=titulo;
    $('indice').textContent=String(indice+1).padStart(2,'0')+' / '+lista.length+' · Modelos provisionales';
    $('detalle').textContent=detalle;
    giro=0;elevacion=angulo;zoom=1;
    fragmento=null;terminado=false;
    suelo.visible=indice<10;
    $('titular').classList.toggle('perfil',!suelo.visible);
    $('creditos').hidden=suelo.visible;
    if(!suelo.visible) {
        $('indice').textContent=String(indice+1).padStart(2,'0')+' / '+lista.length+' · Ensayo sobre el relieve';
        fragmento=perfil(id,grupo,$('ficha'));
        giro=fragmento.giro;
    } else if(id==='elvira'){
        poner(id,1.03,0,0);poner(id,0,0,1.39,.412,1.65);poner(id,-1.03,0,Math.PI,.51,1.65,0,true);
    } else if(id==='reparto'){
        gente.forEach((k,i)=>poner(k,3.15-i*.90,0,(i%3-1)*.19));
    } else if(id==='mula'){
        poner('mula',1.29,0,1.17,.09,1.38,0);poner('mula',-1.28,0,-1.18,.275,1.48,2);
    } else if(id==='puesto'){
        poner(id,1.061,0,.1,0,0,14);poner(id,-1.061,0,-.1,0,0,3);
    } else if(id==='corral'){
        poner('carro',.981,0,-.22,.1,0,2);poner('carro',-.981,0,.13,.1,0,2,true);
    } else if(id==='cuenta'){
        poner('cuenta',0,.1,.07);poner('oveja1',1.15,0,-.91);poner('oveja2',-.93,.22,-.92);poner('oveja3',-1.2,-.68,.78);
    } else if(id==='marcha'||id==='carrera'){
        const v=id==='marcha'?1.65:4.2, t=id==='marcha'?.79394:.53333, dx=id==='marcha'?.98:1.096;
        for(let i=0;i<5;i++)poner('elvira',(2-i)*dx,0,1.56,t*(.045+i*.2),v);
    } else poner(id,0,0,0);
    let tris=0;
    for(const {o} of figuras) o.traverseVisible(q=>{if(q.geometry)tris+=q.geometry.index.count/3});
    $('ficha').innerHTML=figuras.length+(figuras.length===1?' modelo':' modelos')+' · '+tris.toLocaleString('es-ES')+' triángulos<br>Escala métrica · Banco de pruebas';
    parar(pausa);dibujar(0);
}
function dibujar(dt){
    reloj+=dt;
    const [id,,,w,h]=lista[indice];
    const margen=(id==='horno'||id==='molino'||id==='cuenta')?1.12:1;
    // Acercar el objetivo de las vistas de una figura hasta la distancia
    // de lectura de la trama. Se conserva el tamaño en el plano central.
    const cerca=['elvira','ascenso','descenso','curva','mula','cuenta','corral'].includes(id);
    const fov=cerca?45:['marcha','carrera'].includes(id)?48:26;
    if(cam.fov!==fov){cam.fov=fov;cam.updateProjectionMatrix()}
    const pasaje=Math.tan(13*Math.PI/180)/Math.tan(fov*Math.PI/360);
    const d=Math.max((h+.29)/.342,(w+.21)/(cam.aspect*.414))*zoom*margen*pasaje;
    const cy=h*.533;
    cam.position.set(d*Math.sin(giro)*Math.cos(elevacion),cy+d*Math.sin(elevacion),-d*Math.cos(giro)*Math.cos(elevacion));
    if(fragmento){
        const estado=fragmento.dibujar(reloj),p=estado.ancla;
        cam.position.add(p);cam.lookAt(p.x,p.y+cy,p.z);
        if(estado.terminado){terminado=true;parar(true)}
    } else cam.lookAt(0,cy,0);
    escena.fog.near=d+.12;
    escena.fog.far=d+4.0;
    for(const q of figuras) q.o.userData.animate(reloj+q.dt,q.v,q.n,q.activo);
    renderer.render(escena,cam);
}
function frame(t) {
    const dt=Math.max(0,Math.min(.1,(t-antes)/1000));
    antes=t;
    if(!pausa&&!document.hidden)dibujar(dt);
    requestAnimationFrame(frame);
}
function escala(f){zoom=Math.max(.31,Math.min(1.91,zoom*f));dibujar(0)}
function reajustar(){
    cam.aspect=panel.clientWidth/Math.max(1,panel.clientHeight);cam.updateProjectionMatrix();renderer.setSize(panel.clientWidth,panel.clientHeight,false);dibujar(0);
}
function parar(v){
    pausa=v;$('pausa').textContent=terminado?'Repetir':v?'Reanudar':'Pausa';$('pausa').setAttribute('aria-pressed',String(v));
}
for(const [id,titulo] of lista)$('caso').add(new Option(titulo,id));
$('caso').onchange=()=>mostrar($('caso').selectedIndex);
$('anterior').onclick=()=>mostrar(indice-1);
$('siguiente').onclick=()=>mostrar(indice+1);
$('menos').onclick=()=>escala(1.13);
$('mas').onclick=()=>escala(.885);
$('inicio').onclick=()=>mostrar(indice);
$('pausa').onclick=()=>{if(terminado)mostrar(indice);parar(!pausa)};
$('luz').onclick=()=>{
    fria=!fria;
    $('luz').setAttribute('aria-pressed',String(fria));
    luz.position.set(fria?3.5:-4.3,fria?3.4:7,-4);
    luz.color.set(fria?0xbadfff:0xffe6c6);cielo.color.set(fria?0xbaccff:0xe8f5ff);
    rebote.intensity=fria?.47:1.04;
    dibujar(0);
};
canvas.onpointerdown=e=>{drag=e;canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
    if(!drag||drag.pointerId!==e.pointerId)return;
    giro+=(e.clientX-drag.clientX)*.009;elevacion=Math.max(.055,Math.min(1.33,elevacion+(e.clientY-drag.clientY)*.008));
    drag=e;dibujar(0);
};
canvas.onpointerup=canvas.onpointercancel=()=>{drag=null};
canvas.onwheel=e=>{e.preventDefault();escala(Math.exp(e.deltaY*.0009))};
window.addEventListener('keydown',e=>{
    if(['SELECT','BUTTON'].includes(e.target.tagName))return;
    if(e.code==='Space'){e.preventDefault();$('pausa').click()}
    if(e.key==='ArrowRight')mostrar(indice+1);
    if(e.key==='ArrowLeft')mostrar(indice-1);
});
window.addEventListener('resize',reajustar);
parar(pausa);reajustar();mostrar(0);requestAnimationFrame(frame);
window.prueba=(id)=>{parar(true);mostrar(lista.findIndex(a=>a[0]===id));};
