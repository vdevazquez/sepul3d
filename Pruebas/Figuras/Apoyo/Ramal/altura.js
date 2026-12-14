/** Control en la compilación, sin sustituir el cálculo de las poses. */
({partida,altura})=>{
 const g=window.game,st=g.stage,cam=st.cam;
 Object.assign(g.opt,{gentle:false,solar:540,eco:false,eye:false,debug:false,
  names:false,scale:1,light:true,ortho:false,traces:false,cars:false,trees:true});
 g.close();st.resize();
 const medidas=[],fotos=[];
 function tomar(k){
  const c=st.cam.position,o=st.nodes.mula;
  const h=o.getObjectByName('Testera y cabezada').getWorldPosition(c.clone());
  const u=h.clone().project(cam),oreja=o.getObjectByName('Oreja').getWorldPosition(c.clone()).project(cam);
  const dentro=[u,oreja].every(v=>Math.max(Math.abs(v.x),Math.abs(v.y),Math.abs(v.z))<1);
  const r={id:k,camara:c.toArray(),visible:o.visible,ramal:st.cord[0].visible,
   cabezaEnPlano:o.visible&&dentro,proyeccionCabeza:u.toArray(),proyeccionOreja:oreja.toArray(),
   horizontal:Math.hypot(c.x-o.position.x,c.z-o.position.z),altura:c.y-o.position.y,cabeza:c.distanceTo(h)};
  medidas.push(r);
  fotos.push({id:k,img:st.renderer.domElement.toDataURL('image/jpeg',.952).split(',')[1]});
  return r;
 }
 const peor=altura.peor;
 const d=structuredClone(partida);
 Object.assign(d,{lab:true,entry:-1,t:1,p:peor.p,m:altura.m,ma:altura.ma,
   yaw:peor.yaw,a:peor.yaw,zoom:peor.zoom,pitch:peor.pitch});
 d.s.ramal=false;d.s.sacos={S1:'corral',S2:'corral'};delete d.paseo;delete d.rondaLope;
 g.resume(d);
 const w=g.w;
 st.pisadas.avanzar(w);
 w.camera(1/60,false,false);
 const pendiente=w.slope/(1-Math.exp(-5/60));
 for(const [id,delta,zoom] of [['cercana',0,peor.zoom],['libre',.28,peor.zoom],['abierta',-.06,2.85]]){
  Object.assign(w,{camLead:0,side:.26,slope:pendiente,arm:1,pan:0,panTarget:0});
  w.data.pitch=peor.pitch+delta;w.data.zoom=zoom;
  w.camera(1/60,false,false);
  g.draw(1/60,true);
  tomar(id);
 }
 const q=structuredClone(partida);
 w.startWalk(g.main);
 const l=w.follow.line;
 for(const sentido of [-1,1]){
  const inicio=sentido>0?154:181.5,fin=sentido>0?182:154;
  const p=l.at(inicio),b=l.at(inicio+sentido*2);
  Object.assign(q,{lab:true,entry:-1,t:0,p,m:l.at(inicio-sentido*1.8)});q.s.ramal=true;
  q.a=q.yaw=q.ma=Math.atan2(b[0]-p[0],b[1]-p[1]);delete q.paseo;delete q.rondaLope;
  g.resume(q);
  const a=g.w;
  a.startWalk(l,sentido,1.65,fin);
  for(let i=0;i<=750;i++){
   if(i===720||i===750){
    const r=a.act('mula',i===720?'soltar':'tomar');
    if(!r.ok)throw Error(r.texto);
   }
   g.tick(1/60);a.camera(1/60,false,false);
  }
  g.draw(1/60,true);
  tomar(sentido===1?'ida_s2':'vuelta_s2');
 }
 return {medidas,fotos};
}
