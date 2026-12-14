/** Contraste geométrico del zapato y la caña contra todas las aristas
 * próximas, aunque otra cara esté más cerca del centro de la figura.
 * La consulta al índice se añade exclusivamente al módulo cargado en Node.
 */
import {writeFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';

const acceso=registerHooks({load(url,ctx,siguiente){
    const resultado=siguiente(url,ctx);
    if(!url.endsWith('/geo.js'))return resultado;
    const source=Buffer.from(resultado.source).toString('utf8')+'\nexport const cercanas=p=>cells.get(cell(p))||[];\n';
    return {...resultado,source};
}});
const {geo,despues,T,firmas}=await import('./modelo.mjs');
acceso.deregister();
const {grupos,manual}=await import('./series.mjs');
const {medir}=await import('./medir.mjs');
const {min,max,abs,hypot}=Math;

function paredes(p,lab,z){
    const lista=[];
    for(const e of geo.cercanas(p)){
        if(e.mode&&(lab?e.mode<0:e.mode>0))continue;
        if(z>e.top||z+1.79<e.bottom)continue;
        if(e.x0>p[0]+.87||e.x1<p[0]-.87||e.y0>p[1]+.87||e.y1<p[1]-.87)continue;
        const x=e.b[0]-e.a[0],y=e.b[1]-e.a[1],l=hypot(x,y);
        if(l<1e-8)continue;
        const tx=x/l,ty=y/l,dx=p[0]-e.a[0],dy=p[1]-e.a[1];
        const inicio=tx*dx+ty*dy,d=-ty*dx+tx*dy;
        const fuera=abs(inicio-max(0,min(inicio,l)));
        if(hypot(fuera,d)>.79)continue;
        const s=d<0?-1:1;
        lista.push({id:e.id,nx:-ty*s,ny:tx*s,tx,ty,d:abs(d),inicio,l,bajo:e.bottom,alto:e.top});
    }
    return lista;
}

const punto=new T.Vector3(),series={};
for(const [nombre,serie] of grupos.calles()){
    const actor=despues.persona('elvira'),paso=medir(actor);
    const cuerpo=actor.getObjectByName('Escala de cuerpo');
    const piezas=cuerpo.children.filter(o=>o.name==='Pierna y caña').concat(actor.userData.apoyos);
    assert.equal(piezas.length,4);
    const datos=series[nombre]={n:serie.length,cerca:0,vertices:0,cruces:0,peor_mm:0};
    for(const [i,d] of serie.entries()){
        paso(d);
        const muros=paredes([d.x,d.y],d.lab,actor.position.y);
        if(!muros.length)continue;
        datos.cerca++;
        for(const [j,objeto] of piezas.entries()){
            const pos=objeto.geometry.attributes.position;
            datos.vertices+=pos.count;
            let pico=0,testigo;
            for(let k=0;k<pos.count;k++){
                const v=punto.fromBufferAttribute(pos,k).applyMatrix4(objeto.matrixWorld);
                const x=v.x-d.x,y=-v.z-d.y;
                for(const m of muros){
                    if(v.y<m.bajo||v.y>m.alto)continue;
                    const entra=-(x*m.nx+y*m.ny);
                    if(entra<=m.d)continue;
                    const corte=m.inicio+(x*m.tx+y*m.ty)*m.d/entra;
                    if(corte<0||corte>m.l)continue;
                    const mm=1000*(entra-m.d);
                    if(mm<=pico)continue;
                    pico=mm;
                    testigo={i,pared:m.id,vertice:k,pieza:['cañaI','cañaD','botaI','botaD'][j]};
                }
            }
            if(pico>.25)datos.cruces++;
            if(pico>datos.peor_mm)Object.assign(datos,{peor_mm:pico,testigo});
        }
    }
}

// Un cambio de ramal sin paso de reloj no debe replantar ambos pies.
const serie=manual([[.5,0,0],[1.6,0,1.65],[1.1,Math.PI,1.65],[.9,0,0]]);
const actor=despues.persona('elvira'),paso=medir(actor);
let maximo=0;
for(const d of serie){
    const a=paso(d),b=paso({...d,ramal:true}),c=paso(d);
    for(const f of [b,c])for(const [k,q] of f.pies.entries()){
        maximo=max(maximo,q.origen.distanceTo(a.pies[k].origen)*1000);
    }
}
const resumen={firmas,series,cambioSinAvance:{n:serie.length*2,maximo_mm:maximo}};
const texto=JSON.stringify(resumen,null,2)+'\n';
if(process.env.SALIDA)writeFileSync(process.env.SALIDA,texto);
else console.log(texto);
assert.ok(maximo<.001);
for(const [nombre,datos] of Object.entries(series))assert.equal(datos.cruces,0,nombre);
