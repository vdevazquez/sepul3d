import {writeFileSync} from 'node:fs';
import {inicial,arte,req} from '../Oficio/original.mjs';
import {casos,traza,ubicar,redondear as r,grado} from './tramos.mjs';
import * as actual from '../../../PrototipoWeb/figuras.js';
const {Vector3,Quaternion,Matrix4,Plane}=req('three');
const R=180/Math.PI;
const previo=process.env.ANTES==='1';
const version=previo?inicial(arte):actual;
const {persona,sueloVisual:z}=version;
const v=new Vector3(),punto=new Vector3(),centro=new Vector3();
// Contraste geométrico adicional en los cruces. Se prueban, en los ejes
// de la otra bota, los vértices contra los planos de los costados de cada
// anillo. La prueba omite por diseño contactos sin vértices interiores.
function corte(iz,de){
    const g=iz.geometry,[a,b,c]=[new Vector3(),new Vector3(),new Vector3()];
    const xyz=g.attributes.position,mat=new Matrix4(),rel=new Matrix4(),local=new Vector3();
    const zonas=[0,24,36,48].map((inicio,j)=>{
        const offset=j===0?0:3*(44+24*(j-1)),inferior=xyz.getY(inicio),superior=xyz.getY(inicio+12);
        const caras=[];
        for(let i=0;i<24;i++){
            const l=offset+3*i;
            a.fromBufferAttribute(xyz,g.index.getX(l));
            b.fromBufferAttribute(xyz,g.index.getX(l+1));
            c.fromBufferAttribute(xyz,g.index.getX(l+2));
            caras.push(new Plane().setFromCoplanarPoints(a,b,c));
        }
        return {inferior,superior,caras};
    });
    function contra(p1,p2){
        mat.copy(p2.matrixWorld).invert();rel.multiplyMatrices(mat,p1.matrixWorld);
        const e=rel.elements;
        if(Math.hypot(e[12],e[13],e[14])>.43)return 0;
        let mayor=0;
        for(let j=0;j<xyz.count;j++){
            local.fromBufferAttribute(xyz,j).applyMatrix4(rel);
            if(Math.abs(local.x)>.069||local.y<0||local.y>.122||local.z<-.19||local.z>.10)continue;
            for(const z of zonas){
                let dist=Math.min(local.y-z.inferior,z.superior-local.y);
                if(dist<=mayor)continue;
                for(const plano of z.caras){dist=Math.min(dist,-plano.distanceToPoint(local));if(dist<=mayor)break}
                mayor=Math.max(mayor,dist);
            }
        }
        return mayor;
    }
    return ()=>Math.max(contra(iz,de),contra(de,iz))*1000;
}
function evaluar({nombre,tipo,via,modo,vel,pasos,meta},divisor) {
 const o=persona('elvira'),cuerpo=o.getObjectByName('Jubón, manto y cinto');
 const piernas=[];
 o.traverse(q=>{if(q.name==='Pierna y caña')piernas.push(q)});
 const pies=o.userData.apoyos.map((pie,i)=>({pie,caña:piernas[i],j:i}));
 const medidas={},trazos=[];
 const cruceBotas=corte(...o.userData.apoyos);
 let solapes=0;
 let antes,vueloLento=0,ambos=0,duracionAire=0,paradas=0,paso0,giros=0,cruce=0,poses=0;
 const prueba=process.env.TRAZA;
 let q,pieActual;
 function anotar(k,x){
    if(!Number.isFinite(x))throw Error('Valor no finito '+k);
    const m=medidas[k]??={valores:[],mayor:-Infinity};
    m.valores.push(x);
    if(x>m.mayor){m.mayor=x;m.t=q.t;m.m=q.m;m.v=q.v;m.s=q.s;m.pie=pieActual;}
 }
 for(let i=0;i<pasos.length;i+=divisor){
    q=pasos[i];poses++;pieActual=undefined;
    ubicar(o,q,z);
    anotar('velocidad_m_s',q.v);anotar('pendiente_pct',q.s);
    if(q.s>40)anotar('velocidadEnFuertePendiente_m_s',q.v);
    const hip=cuerpo.getWorldPosition(centro).clone();
    const anterior=antes;
    const fot={t:q.t,m:q.m,v:q.v,s:q.s,a:q.a,hip:hip.toArray(),pies:[]};
    if(anterior){
        const dy=hip.y-anterior.hip[1];
        anotar('cinturaVertical_mm',Math.abs(dy)*1e3);
        if(anterior.dy!==undefined)anotar('segundaCintura_mm',Math.abs(dy-anterior.dy)*1e3);
        anotar('giroCuerpo_grados',Math.abs(Math.atan2(Math.sin(q.a-anterior.a),Math.cos(q.a-anterior.a)))*R);
        if(q.v<.09&&anterior.v>=.09){paradas++;paso0=q.t;}
        fot.dy=dy;
    }
    const nSuelos=[];
    for(const a of pies){
        const {pie,caña,j}=a,u=pie.userData,ant=anterior?.pies[j];
        pieActual=j;
        const xyz=pie.geometry.attributes.position,p=pie.getWorldPosition(punto).clone();
        const rot=pie.getWorldQuaternion(new Quaternion());
        const contacto=u.vuelo<=.000001;
        let escote=1e6,hueco=0,penetracion=0;
        function muestra(x,y,t,suela){
            v.set(x,y,t).applyMatrix4(pie.matrixWorld);
            const d=(v.y-z([v.x,-v.z]))*1e3;
            penetracion=Math.max(penetracion,-d);
            if(suela){escote=Math.min(escote,d);hueco=Math.max(hueco,d)}
        }
        for(let l=0;l<xyz.count;l++)muestra(xyz.getX(l),xyz.getY(l),xyz.getZ(l),Math.abs(xyz.getY(l))<1e-7);
        for(let l=0;l<12;l++){
            const n=(l+1)%12;
            const x=.5*(xyz.getX(l)+xyz.getX(n)),t=.5*(xyz.getZ(l)+xyz.getZ(n));
            muestra(x,0,t,true);muestra(.5*x,0,.5*t-.023,true);
        }
        muestra(0,0,-.046,true);muestra(0,0,0,true);
        if(u.testigoMundo){
            const [x,y,t]=u.testigoMundo;escote=Math.min(escote,(y-z([x,-t]))*1e3);
        }
        anotar('penetracion_mm',penetracion);
        if(contacto){
            anotar('contacto_mm',Math.abs(escote));anotar('extremoLevantado_mm',hueco);
        }
        anotar('vuelo_mm',u.vuelo*1e3);
        const tobillo=v.set(0,.087,0).applyMatrix4(pie.matrixWorld).clone();
        const gemelo=v.set(0,-.401,0).applyMatrix4(caña.matrixWorld);
        anotar('desfaseTobillo_mm',tobillo.distanceTo(gemelo)*1e3);
        const posRodilla=caña.getWorldPosition(new Vector3());
        const dato={p:p.toArray(),rot:rot.toArray(),contacto,plantado:u.plantado,vuelo:u.vuelo,
            x:pie.position.x,z:pie.position.z,rodilla:posRodilla.toArray(),paro:!!u.parada,giro:!!u.enlace?.giro};
        if(u.soltarGiro)giros++;
        if(ant){
            const cambio=p.clone().sub(v.fromArray(ant.p)),d=cambio.length()*1e3;
            const giro=rot.angleTo(new Quaternion().fromArray(ant.rot))*R;
            anotar('pie_mm',d);anotar('giroPie_grados',giro);
            anotar('rodilla_mm',posRodilla.distanceTo(v.fromArray(ant.rodilla))*1e3);
            if(ant.dv)anotar('segundaPie_mm',cambio.distanceTo(v.fromArray(ant.dv))*1e3);
            if(ant.plantado&&u.plantado)anotar('derivaEnApoyo_mm',d);
            if(ant.contacto&&contacto){
               anotar('deslizamiento_mm',d);anotar('giroApoyado_grados',giro);
            }
            if(ant.contacto&&!contacto)anotar('despegue_mm',d);
            if(!ant.contacto&&contacto)anotar('aterrizaje_mm',d);
            if(q.v<=.09&&paso0!==undefined&&q.t-paso0<.64)anotar('frenada_mm',d);
            dato.dv=cambio.toArray();
        }
        fot.pies.push(dato);
        nSuelos.push(escote);
    }
    const [iz,de]=fot.pies;
    const ancho=de.x-iz.x;
    if(ancho<-.03)cruce++;
    pieActual=undefined;
    anotar('inversionLateral_mm',Math.max(0,-ancho)*1000);
    const profundidad=cruceBotas();anotar('botaEnBota_mm',profundidad);
    if(profundidad>.5)solapes++;
    if(nSuelos.every(x=>x>1)&&q.v<1.7){
      ambos++;vueloLento++;duracionAire=Math.max(duracionAire,vueloLento*divisor/60);
    }else vueloLento=0;
    antes=fot;
    if(prueba)trazos.push(fot);
 }
 if(prueba)writeFileSync(prueba,JSON.stringify(trazos));
 const informes={};
 for(const [k,{valores,t,m,v,s,pie}] of Object.entries(medidas)){
    valores.sort((a,b)=>a-b);
    const n=valores.length;
    informes[k]={n,p95:r(valores[Math.floor(.95*n)]),max:r(valores.at(-1)),t:r(t),m:r(m),v:r(v),s:r(s),pie};
 }
 return {tipo,modo,via,vel,meta,poses,hz:60/divisor,paradas,giros,cruce,solapes,ambos,duracionAire_s:r(duracionAire),medidas:informes};
}
const filtro=process.argv.slice(2);
const informe={version:previo?'previa':'actual',casos:{}};
let cresta=[0,0],tramo=[0,0];
for(let i=10;i<1846;i++){
 const m=i*.05,q=grado(m);
 if(q>cresta[1])cresta=[m,q];
 if(m<10&&q>tramo[1])tramo=[m,q];
}
informe.maximo1m=cresta.map(r);informe.maximoPie1m=tramo.map(r);
for(const c of casos){
    if(filtro.length&&!filtro.includes(c[0]))continue;
    const ruta=traza(c);
    for(const divisor of (process.env.DIV?process.env.DIV.split(',').map(Number):[1,2,4])){
        const id=c[0]+'_'+60/divisor;
        const a=informe.casos[id]=evaluar(ruta,divisor);
        const val=k=>a.medidas[k]?.max?.toFixed(1)??'-';
        const resumen=['pie_mm','segundaPie_mm','deslizamiento_mm','giroPie_grados','giroApoyado_grados','cinturaVertical_mm','desfaseTobillo_mm','aterrizaje_mm','despegue_mm','frenada_mm','extremoLevantado_mm','penetracion_mm'].map(val);
        console.log(id,a.poses,a.ambos,a.cruce,a.solapes,val('botaEnBota_mm'),...resumen);
    }
}
const nombre=previo?'control.json':'resultado.json';
if(!filtro.length||process.env.SALIDA)writeFileSync(process.env.SALIDA??new URL('./'+nombre,import.meta.url),JSON.stringify(informe,null,2)+'\n');
