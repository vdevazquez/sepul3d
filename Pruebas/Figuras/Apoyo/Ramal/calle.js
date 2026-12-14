/** Control en el juego compilado. Conserva los 60 pasos por segundo.
 * Las fotos proceden del lienzo de la escena, antes de los rótulos HTML.
 */
({partida,sentido,cuadros,suave,retomar})=>{
 const g=window.game,st=g.stage,cam=st.cam;
 g.close();Object.assign(g.opt,{gentle:suave,solar:540,eco:false,eye:false,debug:false,
  names:false,scale:1,light:true,ortho:false,traces:false,cars:false,trees:true});
 st.resize();
 g.w.data.lab=true;g.w.startWalk(g.main);
 const l=g.w.follow.line;
 const inicio=sentido>0?154:181.5,fin=sentido>0?182:154;
 const d=structuredClone(partida),a=l.at(inicio),b=l.at(inicio+sentido*2);
 Object.assign(d,{lab:true,entry:-1,t:0,p:a,m:l.at(inicio-sentido*1.8)});d.s.ramal=true;
 d.a=d.yaw=d.ma=Math.atan2(b[0]-a[0],b[1]-a[1]);delete d.paseo;delete d.rondaLope;
 g.resume(d);
 const w=g.w;
 w.startWalk(l,sentido,1.65,fin);
 const r=st.renderer,actualizar=r.render.bind(r);
 let i=0,mostrar=false,oculta=0,n=0,camina=true;
 r.render=(...args)=>{if(mostrar)return actualizar(...args)};
 const fig=st.nodes.elvira,punto=fig.position.clone(),fotos=new Set(cuadros);
 const papel=h=>{
   fig.getWorldPosition(punto);punto.y+=h;
   punto.project(cam);return [640*(1+punto.x),360*(1-punto.y)];
 };
 window.controlAzogue=()=>{
  const tomas=[];
  for(let j=0;j<90&&camina;j++,i++){
   if(retomar&&(i===720||i===750)){
    const q=w.act('mula',i===720?'soltar':'tomar');
    if(!q.ok)throw Error(q.texto);
   }
   g.tick(1/60);
   w.camera(1/60,false,suave);
   mostrar=fotos.has(i);
   st.draw(w,1/60,g.menu,true);
   const p=l.near(w.data.p).m,m=l.near(w.data.m).m;
   if(p>=161&&p<=177){n++;if(!st.nodes.mula.visible)oculta++}
   if(mostrar)tomas.push({
    i,p,m,cabeza:papel(1.58),torso:papel(1.08),camara:cam.position.toArray(),
    mula:st.nodes.mula.visible,ramal:st.cord[0].visible,sacos:w.data.s.sacos,
    pixels:[r.domElement.width,r.domElement.height],
    img:r.domElement.toDataURL('image/jpeg',.952).split(',')[1]});
   camina=!!w.follow;
  }
  return {i,tomas,oculta,n,camina,fin:l.near(w.data.p).m};
 };
}
