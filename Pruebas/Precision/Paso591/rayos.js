n=>{
 const out=window.advance(n,true)
 const {w,main,stage}=game,{cam,scene}=stage
 const pts=n===5580?
 [[301,360],[294,373],[297,375],[296,379],[310,380],[314,380],[311,387],[290,389],[350,340],[355,313],[355,316],[355,320],[360,322],[365,326],[365,334],[364,348],[370,333],[374,334],[376,326],[391,310],[398,306],[401,299],[411,300],[418,299],[420,292],[442,278],[450,273],[365,357],[370,385],[375,406],[383,440],[402,358],[444,326],[430,283],[433,298],[477,254],[637,288],[612,374],[553,426],[594,404],[654,449],[592,400],[532,250],[510,240],[465,237],[639,348],[648,403]]:
 [[5,110],[27,124],[67,154],[92,187],[146,188],[126,194],[153,221],[226,222],[265,224],[312,216],[333,218],[325,225],[345,227],[368,218],[374,223],[395,229],[411,231],[432,227],[475,219],[550,215],[565,226],[580,244],[657,262],[864,281],[818,329],[774,353],[740,331],[799,341],[724,363],[38,249],[111,246],[176,232],[198,248],[293,254],[318,275],[361,298],[388,337],[249,358],[191,385],[279,406],[39,378],[36,353],[20,345],[139,336],[13,313],[418,417],[517,499],[406,258],[485,235],[554,234]]
 const rayos=new window.pruebaRayos()
 const candidatos=[]
 scene.traverseVisible(o=>{if(o.isMesh&&o.material?.visible!==false)candidatos.push(o)})
 const r=v=>+v.toFixed(5),v=p=>[r(p.x),r(-p.z),r(p.y)]
 const lecturas=[]
 for(const [x,y] of pts){
   rayos.setFromCamera({x:(x-512)/512,y:(288-y)/288},cam)
   const todos=rayos.intersectObjects(candidatos,false),hit=todos[0]
   if(!hit)continue
   const o=hit.object,ii=hit.faceIndex
   let id=o
   const nombres=[]
   while(id){if(id.name)nombres.push(id.name);id=id.parent}
   const normal=v(hit.face.normal.clone().transformDirection(o.matrixWorld))
   const vertices=['a','b','c'].map(k=>v(hit.point.clone().fromBufferAttribute(o.geometry.attributes.position,hit.face[k]).applyMatrix4(o.matrixWorld)))
   lecturas.push({pixel:[x,y],nombre:nombres,coincidentes:todos.slice(1).filter(t=>t.distance<hit.distance+.0001).map(t=>t.object.name||t.object.userData?.fija||''),tipo:o.userData?.fija??null,indice:ii,color:o.material.color?.getHexString(),xyz:v(hit.point),normal,vertices})
 }
 return {img:out.img,i:out.i,p:w.data.p,pk:main.near(w.data.p).m,camara:stage.view,fov:cam.fov,lecturas}
}
