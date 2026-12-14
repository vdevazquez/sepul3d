/** Fragmentos del terreno del juego para observar el apoyo desde cualquier ángulo.
 * El origen se mantiene en un múltiplo de 0,50 m, al igual que las aristas.
 * El movimiento reproduce los mismos pasos de 1/60 s que apoyos.mjs.
 */
import * as T from 'three';
import {persona,sueloVisual as cota} from '../../PrototipoWeb/figuras.js';
import {recorte} from './recorte.mjs';
import {path,hill,main} from '../../PrototipoWeb/geo.js';
import C from '../../PrototipoWeb/control.json' with {type:'json'};

const datos={
    ascenso:[hill,C.subir,42,1.32],
    descenso:[path(hill.points.slice().reverse()),C.bajar,3.8,-1.58],
    curva:[main,C.andar,152.2675,-1.75]
};
const cifra=(v,n=2)=>v.toFixed(n).replace('.',',');
export function perfil(id,grupo,pie) {
    const [ruta,vel,metro,lado]=datos[id];
    const sample=Math.round(60*metro/vel);
    const [cx,cy]=ruta.at(sample*vel/60), x0=Math.round(2*cx)*.5, y0=Math.round(2*cy)*.5,z0=cota([x0,y0]);
    const dir=s=>{
        const a=ruta.at(s-.27),b=ruta.at(s+.27);
        return Math.atan2(b[0]-a[0],b[1]-a[1]);
    };
    const g=recorte(T,x0-7,y0+7,29,29,cota,x0,y0,z0);
    const m=new T.Mesh(g,new T.MeshStandardMaterial({color:0xc2b598,roughness:.897,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}));
    m.receiveShadow=true;grupo.add(m);
    const lineas=new T.LineSegments(new T.WireframeGeometry(g),new T.LineBasicMaterial({color:0x435c53,transparent:true,opacity:.32,depthWrite:false}));
    grupo.add(lineas);
    const eje=[];
    for(let i=-500;i<=500;i++){
        const [x,y]=ruta.at(metro+.01*i);
        eje.push(new T.Vector3(x-x0,cota([x,y])-z0+.007,-y+y0));
    }
    const traza=new T.Line(new T.BufferGeometry().setFromPoints(eje),new T.LineBasicMaterial({color:0xf8e8ae,transparent:true,opacity:.86}));
    grupo.add(traza);
    const o=persona('elvira'),origen=new T.Group(),ancla=new T.Vector3();
    origen.position.set(-x0,-z0,y0);origen.add(o);grupo.add(origen);
    const marcador=new T.MeshBasicMaterial({color:0x934020,opacity:.85,transparent:true,depthWrite:false});
    const marcas=o.userData.apoyos.map(()=>{
        const anillo=new T.Mesh(new T.RingGeometry(.168,.181,48).rotateX(-Math.PI/2),marcador);
        grupo.add(anillo);
        return anillo;
    });
    let indice=-1;
    const paso=i=>{
        const t=i/60,s=t*vel,[x,y]=ruta.at(s),h=cota([x,y]),a=dir(s),sa=Math.sin(a),ca=Math.cos(a);
        o.position.set(x,h,-y);
        o.rotation.y=-a;
        o.userData.animate(t,vel,0,false,(u,w)=>cota([x+ca*u-sa*w,y-sa*u-ca*w])-h);
    };
    const hasta=Math.min(Math.floor(60*ruta.length/vel),sample+Math.round(134/vel));
    const dibujar=transcurrido=>{
        const fin=Math.min(hasta,sample+Math.floor(transcurrido*60));
        for(;indice<fin;indice++)paso(indice+1);
        o.updateWorldMatrix(true,true);o.getWorldPosition(ancla);
        for(let i=0;i<marcas.length;i++){
            const p=o.userData.apoyos[i],a=marcas[i];
            a.visible=p.userData.plantado;
            if(!a.visible)continue;
            p.getWorldPosition(a.position);
            const atributo=a.geometry.attributes.position;
            for(let j=0;j<atributo.count;j++){
                const x=x0+a.position.x+atributo.getX(j),y=y0-a.position.z-atributo.getZ(j);
                atributo.setY(j,cota([x,y])-z0-a.position.y+.007);
            }
            atributo.needsUpdate=true;
        }
        const s=indice*vel/60;
        const h0=cota(ruta.at(s-.5)),h1=cota(ruta.at(s+.5));
        pie.innerHTML='E '+cifra(x0+ancla.x+437250)+' · N '+cifra(y0-ancla.z+4572050)+'<br>Cota '+cifra(900+z0+ancla.y)+' m · Pendiente en 1 m '+cifra(100*(h1-h0),1)+' %<br>Ensayo '+cifra(indice/60)+' s · '+cifra(s)+' m';
        return {ancla,terminado:fin===hasta};
    };
    return {dibujar,giro:dir(metro)+lado};
}
