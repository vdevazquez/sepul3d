/** Se ejecuta dentro del HTML real con ?qa=1. Se limita el envío de cuadros
 * a WebGL, conservando el reloj, las entradas, la cámara y las poses de Stage. */
({tipo,fotos})=>{
    const g=window.game,st=g.stage,r=st.renderer;
    const manual=tipo==='teclas';
    if(manual){
        g.close();
        const d=g.spawn(),a=g.hill.at(88.41-.27),b=g.hill.at(88.41+.27);
        d.entry=-1;d.lab=true;d.p=g.hill.at(88.41);d.a=d.yaw=Math.atan2(b[0]-a[0],b[1]-a[1]);
        g.resume(d);g.opt.solar=540;
    }
    const el=st.nodes.elvira,botas=el.userData.apoyos,punto=el.position.clone();
    const piernas=[];el.traverse(o=>{if(o.name==='Pierna y caña')piernas.push(o)});
    const firme=new Map(),relieve=new Map(),lotes={};
    const linea=tipo==='ruta'?g.main:g.hill;
    const celda=x=>Math.floor(2*x);
    // Muestrear el vértice real del pavimento que llega al renderer. Se
    // conserva el índice original de los triángulos, incluida la parte alta.
    st.scene.traverse(o=>{
        if(!o.isMesh)return;
        const pavimento=o.userData.fija==='firme';
        if(!pavimento&&o.userData.fija!=='suelo')return;
        const indice=pavimento?firme:relieve;
        o.updateWorldMatrix(true,false);
        const g=o.geometry,xyz=g.attributes.position,A=g.index?.array;
        if(!pavimento&&g.boundingBox){
            const {min:a,max:b}=g.boundingBox;
            const r=Math.hypot(b.x-a.x,b.z-a.z)/2;
            if(linea.near([.5*(a.x+b.x),-.5*(a.z+b.z)]).d>r+4)return;
        }
        const pos=i=>punto.fromBufferAttribute(xyz,i).applyMatrix4(o.matrixWorld).toArray();
        const cantidad=A?.length??xyz.count;
        if(pavimento)lotes[o.name]=cantidad/3;
        for(let i=0;i<cantidad;i+=3){
            const [x,y,z]=pos(A?A[i]:i),[u,v,a]=pos(A?A[i+1]:i+1),[w,t,b]=pos(A?A[i+2]:i+2);
            const ux=u-x,uz=a-z,wx=w-x,wz=b-z;
            const det=ux*wz-uz*wx;
            if(Math.abs(det)<1e-10)continue;
            const datos={x,z,y,uy:v-y,wy:t-y,a:wz/det,b:-wx/det,c:-uz/det,d:ux/det,n:o.name||'rejilla',o};
            for(let f=celda(Math.min(z,a,b));f<=celda(Math.max(z,a,b));f++)
            for(let c=celda(Math.min(x,u,w));c<=celda(Math.max(x,u,w));c++){
                const k=f*1000+c;
                if(!indice.has(k))indice.set(k,[]);
                indice.get(k).push(datos);
            }
        }
    });
    function medirPunto(p,indice) {
        const lista=indice.get(celda(p.z)*1000+celda(p.x));if(!lista)return;
        for(const a of lista){
            if(!a.o.visible||!a.o.parent.visible)continue;
            const x=p.x-a.x,z=p.z-a.z,u=x*a.a+z*a.b,v=x*a.c+z*a.d;
            if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return [(p.y-a.y-u*a.uy-v*a.wy)*1000,a.n];
        }
    }
    const rep={tipo,lotes,cuadros:0,capturas:{},visibles:0,ocultos:0,paresEnContacto:0,apoyos:0,
        apoyosEnPavimento:0,apoyosCompletos:0,fueraDelEncuadre:0,ambosFueraDelEncuadre:0,
        testigos:0,deriva_mm:0,giro_grados:0,desfase_mm:0,penetracion_mm:0,separacion_mm:0,
        marcas:[],muestrasPorFirme:{},picos:{},tramosOcultos:[],
        relieve_mm:0,perforacionRelieve_mm:0,entreSuperficies_mm:0,muestrasPorRelieve:{},sinRelieve:0,
        recorteCentro_px:0,recorteContorno_px:0,contornoFuera:0,tramosRecorte:[],
        margenInferior_px:innerHeight};
    const envio=r.render;
    let dibujar=false,anterior=[null,null],j=0,paso=-1;
    r.render=function(...args){if(dibujar)return envio.apply(this,args)};
    const vector=()=>el.position.clone();
    function pico(clave,v,pie){
        if(!Number.isFinite(v))throw Error(clave+' no finito');
        if(rep[clave]>=v)return;
        rep[clave]=v;
        rep.picos[clave]={j,pie,t:g.w.data.t,p:g.w.data.p};
    }
    // Al tomar la mula queda desplegado el rastro entero. Esta lectura
    // usa las matrices de la partida y los vértices antes del sombreado.
    function pistas(){
        const filas={};
        for(const [id,o] of Object.entries(st.nodes)){
            if(!(id==='huellas'||id==='grano'||id.startsWith('rastro'))||!o.visible)continue;
            o.updateWorldMatrix(true,true);
            const m=o.children[0],xyz=m.geometry.attributes.position;
            let bajo=Infinity,alto=-Infinity,contacto=Infinity,n=0;
            for(let i=0;i<xyz.count;i++) {
                punto.fromBufferAttribute(xyz,i).applyMatrix4(m.matrixWorld);
                const h=medirPunto(punto,relieve);
                if(!h)throw Error('Sin terreno para '+id);
                bajo=Math.min(bajo,h[0]);alto=Math.max(alto,h[0]);
                const f=medirPunto(punto,firme);
                if(f){contacto=Math.min(contacto,f[0]);n++}
            }
            filas[id]={p:o.position.toArray(),rumbo:-o.rotation.y,
                vertices:xyz.count,testigosPavimento:n,
                menorCota_mm:bajo,mayorCota_mm:alto,menorPavimento_mm:n?contacto:null};
        }
        return {indice:j,filas};
    }
    function postura(){
        const d=g.w.data;
        const metrica=linea.near(d.p);
        const datos={t:d.t,m:metrica.m,p:d.p,v:g.w.speed,a:d.a,visible:el.visible,camara:st.view};
        if(!el.visible){
            anterior=[null,null];
            rep.ocultos++;
            const tramo=rep.tramosOcultos.at(-1);
            if(tramo&&tramo[1]===j-1)tramo[1]=j;
            else rep.tramosOcultos.push([j,j]);
            return datos;
        }
        rep.visibles++;
        el.updateWorldMatrix(true,true);
        datos.pies=botas.map((p,k)=>{
            const pos=p.getWorldPosition(vector()),rot=p.getWorldQuaternion(p.quaternion.clone());
            const u=p.userData,enSuelo=u.vuelo<=1e-6;
            const p0=anterior[k];
            const datos={enSuelo,centro:pos.toArray(),pantalla:pos.clone().project(st.cam).toArray(),vuelo:u.vuelo};
            const [u0,v0,w0]=datos.pantalla;
            datos.enVista=Math.abs(u0)<=1&&Math.abs(v0)<=1&&Math.abs(w0)<=1;
            if(!datos.enVista){
                rep.fueraDelEncuadre++;
                const tramo=rep.tramosRecorte.at(-1);
                if(tramo&&tramo[1]===j-1&&tramo[2]===k)tramo[1]=j;
                else rep.tramosRecorte.push([j,j,k]);
            }
            const recorte=(x,y)=>Math.max(0,(Math.abs(x)-1)*innerWidth/2,(Math.abs(y)-1)*innerHeight/2);
            pico('recorteCentro_px',recorte(u0,v0),k);
            const xyz=p.geometry.attributes.position;
            let borde=0,margen=innerHeight;
            for(let i=0;i<12;i++){
                punto.fromBufferAttribute(xyz,i).applyMatrix4(p.matrixWorld).project(st.cam);
                borde=Math.max(borde,recorte(punto.x,punto.y));
                margen=Math.min(margen,(1+punto.y)*innerHeight/2);
            }
            if(margen<rep.margenInferior_px){
                rep.margenInferior_px=margen;
                rep.picos.margenInferior_px={j,pie:k,t:d.t,p:d.p};
            }
            datos.margenInferior_px=margen;
            if(borde>0)rep.contornoFuera++;
            datos.recorteContorno_px=borde;
            pico('recorteContorno_px',borde,k);
            const tobillo=vector().set(0,.087,0).applyMatrix4(p.matrixWorld);
            const pierna=vector().set(0,-.401,0).applyMatrix4(piernas[k].matrixWorld);
            pico('desfase_mm',tobillo.distanceTo(pierna)*1e3,k);
            if(p0&&p0.enSuelo&&enSuelo) {
                rep.paresEnContacto++;
                datos.deriva_mm=pos.distanceTo(p0.pos)*1e3;
                datos.giro_grados=rot.angleTo(p0.rot)*180/Math.PI;
                pico('deriva_mm',datos.deriva_mm,k);
                pico('giro_grados',datos.giro_grados,k);
            }
            anterior[k]={pos,rot,enSuelo};
            if(!enSuelo)return datos;
            rep.apoyos++;
            if(!p0?.enSuelo)paso++;
            let menor=Infinity,mayor=0,n=0,f=0,base=Infinity,h=0;
            const medir=p=>{
                n++;
                const suelo=medirPunto(p,relieve);
                if(!suelo)rep.sinRelieve++;
                else{
                    const [d,nombre]=suelo;
                    h++;
                    rep.muestrasPorRelieve[nombre]=(rep.muestrasPorRelieve[nombre]??0)+1;
                    base=Math.min(base,d);
                    pico('perforacionRelieve_mm',-d,k);
                }
                const q=medirPunto(p,firme);if(!q)return;
                f++;rep.testigos++;
                const [d,nombre]=q;
                if(suelo)pico('entreSuperficies_mm',Math.abs(d-suelo[0]),k);
                menor=Math.min(menor,d);mayor=Math.max(mayor,d);
                rep.muestrasPorFirme[nombre]=(rep.muestrasPorFirme[nombre]??0)+1;
                pico('penetracion_mm',-d,k);
            };
            for(let r=0;r<12;r++){
                const t=(r+1)%12;
                medir(punto.fromBufferAttribute(xyz,r).applyMatrix4(p.matrixWorld));
                medir(punto.set(.5*(xyz.getX(r)+xyz.getX(t)),0,.5*(xyz.getZ(r)+xyz.getZ(t))).applyMatrix4(p.matrixWorld));
            }
            for(const z of [0,-.135,-.092,-.045,.045])medir(punto.set(0,0,z).applyMatrix4(p.matrixWorld));
            if(u.testigoMundo)medir(punto.fromArray(u.testigoMundo));
            if(h===n){datos.relieve_mm=base;pico('relieve_mm',Math.abs(base),k)}
            if(f){
                rep.apoyosEnPavimento++;
                datos.puntos=f;datos.contacto_mm=menor;datos.extremo_mm=mayor;
                if(f===n){rep.apoyosCompletos++;pico('separacion_mm',Math.abs(menor),k)}
            }
            return datos;
        });
        if(datos.pies.every(p=>!p.enVista))rep.ambosFueraDelEncuadre++;
        return datos;
    }
    const ejecutar=limite=>{
        const fotosCapturadas=[];
        let fin=false;
        for(;j<limite&&!fin;j++){
            dibujar=!!fotos[j];
            if(manual){
                const u=g.input(1/60);
                if(rep.marcas.at(-1)?.[1]!==u.y)rep.marcas.push([j,u.y]);
                g.tick(1/60,u);g.draw(1/60);
            }else fin=window.advance(j+1).done;
            const q=postura();
            if(tipo==='ruta'&&j===56)rep.pistas=pistas();
            if(dibujar){
                q.indice=j;q.triangulos=r.info.render.triangles;q.llamadas=r.info.render.calls;
                rep.capturas[fotos[j]]=q;
                fotosCapturadas.push([fotos[j],r.domElement.toDataURL('image/jpeg',.965).split(',')[1]]);
            }
            rep.cuadros++;
        }
        return {fin,i:j,fotosCapturadas};
    };
    window.ensayoApoyo={ejecutar,terminar(){
        r.render=envio;
        if(!manual)rep.marcas=window.record;
        rep.fovVertical=st.cam.fov;rep.pisadas=paso+1;
        return rep;
    }};
    return {tipo,lotes};
}
