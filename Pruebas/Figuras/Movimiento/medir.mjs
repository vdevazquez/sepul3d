/** Del cuerpo local al espacio mundial. La medida de la rodilla usa las
 * direcciones de muslo y caña, y no un ángulo de Euler del tobillo.
 */
import {T} from './modelo.mjs';
const {Vector3,Quaternion}=T;
export const {min,max,sin,cos,hypot,atan2,PI,abs}=Math,ang=t=>atan2(sin(t),cos(t)),rad=180/PI;
const local=(o,p)=>new Vector3(...p).applyMatrix4(o.matrixWorld);
const calculo=(o,k)=>{
 const p=o.getObjectByName('Escala de cuerpo');
 const caminar=nombre=>{const out=[];o.traverse(b=>{if(b.name===nombre)out.push(b)});return out[k]};
 const muslo=caminar('Muslo cubierto')||caminar('Muslo'),caña=caminar('Pierna y caña'),manga=caminar('Manga'),mano=caminar('Antebrazo y mano');
 const pie=o.userData.apoyos[k];
 const punto=(x,y,z)=>new Vector3(x,y,z);
 const v=()=>new Vector3();
 const localiza=(o,x=0,y=0,z=0)=>p.worldToLocal(o.localToWorld(punto(x,y,z)));
 return ()=>{
    const c=localiza(muslo),r=localiza(caña),t=localiza(pie,0,.087),b=localiza(pie),s=localiza(manga),h=localiza(mano,0,-.287,-.008);
    const g=punto(0,-1,0).applyQuaternion(muslo.quaternion),d=punto(0,-1,0).applyQuaternion(caña.quaternion);
    const dir=punto(0,0,-1).applyQuaternion(pie.quaternion);
    return {c,r,t,b,s,h,um:ang(manga.rotation.x)*rad,pm:atan2(-g.z,-g.y)*rad,ang:Math.acos(min(1,max(-1,g.dot(d))))*rad,pitch:Math.asin(dir.y)*rad,desfase:t.distanceTo(localiza(caña,0,-.401)),st:pie.userData.vuelo,libre:pie.userData.despeje??pie.userData.vuelo,contacto:pie.userData.vuelo<=1e-6,fase:pie.userData.fase,origen:pie.getWorldPosition(v()),rot:pie.getWorldQuaternion(new Quaternion()),rodilla:caña.getWorldPosition(v()),mano:local(mano,[0,-.287,-.008])};
 };
};
export function medir(o){
 const t=o.getObjectByName('Jubón, manto y cinto');
 const captura=[0,1].map(k=>calculo(o,k));
 return (q)=>{
  const {x,y,a,suelo,t:tiempo,v,mando,ramal}=q;
  o.position.set(x,suelo(x,y),-y);o.rotation.y=-a;
  const h=o.position.y;
  o.userData.mando=mando;
  o.userData.lab=q.lab;
  const piso=(u,w)=>suelo(x+cos(a)*u-sin(a)*w,y-sin(a)*u-cos(a)*w)-h;
  o.userData.animate(tiempo,v,0,!!ramal,piso);
  o.updateMatrixWorld(true);
  const pies=captura.map(f=>f());
  return {v,t:tiempo,a,f:o.userData.ciclo,pies,cadera:t.position.clone(),cintura:t.getWorldPosition(new Vector3()),tronco:t.rotation.clone(),m:o.userData.movimiento};
 };
}
const dif=(result,key)=>result.map(d=>d.pies[1][key].z-d.pies[0][key].z);
const corr=(a,b)=>{
 const n=a.length,s=a.reduce((s,x)=>s+x,0)/n,t=b.reduce((s,x)=>s+x,0)/n;
 return a.reduce((r,x,i)=>r+(x-s)*(b[i]-t),0)/Math.sqrt(a.reduce((r,x)=>r+(x-s)**2,0)*b.reduce((r,x)=>r+(x-t)**2,0));
};
export function informe(resultado){
 const p={cadera:[],ang:[],um:[],pitch:[],desfase:[],mano:[],desvio:[],pies:[],rodilla:[],giro:[],apoyo:[],lateral:[],sep:[],pelvis:[]},doble=[],apoyos=[[],[]],contactos=[];
 let deriva=0,sin=0,giros=0,cruces=0,encuentros=0,homolateral=0,abiertas=0;
 const fr=dif(resultado,'b'),pal=dif(resultado,'h'),hom=dif(resultado,'s'),pel=dif(resultado,'c');
 for(let i=0;i<resultado.length;i++){
   const d=resultado[i],a=resultado[i-1];
   p.cadera.push(d.cadera.y);p.lateral.push(d.cadera.x);p.pelvis.push(d.pies[0].c.z-d.pies[1].c.z);
   if(abs(fr[i])>.38){abiertas++;if(fr[i]*pal[i]>0)homolateral++}
   const [iz,de]=d.pies;
   if(iz.b.x>de.b.x)cruces++;
   p.sep.push(iz.b.distanceTo(de.b));
   if(d.v<1.7&&d.pies.every(f=>f.libre>.001))sin++;
   if(d.pies.every(f=>f.libre<.001))doble.push(i);
   if(a){
     p.desvio.push(abs(a.cintura.y-d.cintura.y));
     if(i>1)p.apoyo.push(abs(d.cintura.y-2*a.cintura.y+resultado[i-2].cintura.y));
   }
   for(const [k,q] of d.pies.entries()){
     p.ang.push(q.ang);p.um.push(q.pm);p.pitch.push(q.pitch);p.desfase.push(q.desfase);
     const ant=a?.pies[k];
     if(!ant)continue;
     const ds=q.origen.distanceTo(ant.origen),an=q.rot.angleTo(ant.rot)*rad;
     p.pies.push(ds);p.rodilla.push(q.rodilla.distanceTo(ant.rodilla));p.giro.push(an);p.mano.push(q.mano.distanceTo(ant.mano));
     if(ant.contacto&&q.contacto){deriva=max(deriva,ds);giros=max(giros,an)}
     if(!ant.contacto&&q.contacto)apoyos[k].push(i);
     if(ant.libre>=.001&&q.libre<.001)contactos.push(i);
   }
 }
 const rnd=x=>Number(x.toFixed(5));
 const stats=a=>{a.sort((x,y)=>x-y);return [a[0],a[Math.floor(a.length*.95)],a.at(-1)].map(rnd)};
 const n=resultado.length,dt=resultado.at(-1).t-resultado[0].t;
 const cadence=apoyos.map(a=>(a.length-1)/(a.at(-1)-a[0])*(n-1)/dt*120);
 return {n,cadencia:rnd((cadence[0]+cadence[1])*.5),palmaCo:rnd(corr(fr,pal)),hombrosCo:rnd(corr(fr,hom)),pelvisCo:rnd(corr(fr,pel)),homolateral,abiertas,deriva:rnd(deriva),giroApoyo:rnd(giros),cruces,sin,doble:rnd(doble.length/n),cuenta:contactos.length,...Object.fromEntries(Object.entries(p).map(([k,v])=>[k,stats(v)]))};
}

// La misma sonda de Pruebas/Figuras/Apoyo/recoger.mjs.
const {Matrix4,Plane}=T;
// Contraste geométrico adicional en los cruces. Se prueban, en los ejes
// de la otra bota, los vértices contra los planos de los costados de cada
// anillo. La prueba omite por diseño contactos sin vértices interiores.
export function corte(iz,de){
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
