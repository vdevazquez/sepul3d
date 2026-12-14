n=>{
 const out=window.advance(n*2,true)
 const {w,main,stage}=game,{cam,scene}=stage
 const pts=n===2600?
 [[200,298],[200,307],[205,316],[210,325],[240,327],[155,345],[290,340],[405,337],[409,343],[370,343],[299,326],[271,327],[255,334],[248,350],[194,351],[224,349],[256,352],[280,347],[179,364],[171,360],[263,358],[227,364],[242,345],[291,334],[332,335],[230,338],[215,342],[205,346],[320,340],[198,342],[180,349],[260,365],[205,358],[200,363],[200,374],[318,340],[305,353],[240,359],[205,370],[165,372],[120,382],[1100,330],[1134,359],[1140,395]]:
 [[650,159],[650,178],[679,172],[707,158],[725,143],[742,139],[746,123],[762,112],[755,114],[755,124],[766,126],[774,100],[766,101],[775,118],[780,103],[785,130],[794,141],[636,140],[150,440],[315,447],[760,108],[760,130],[768,133],[765,127],[771,107],[773,114],[780,85],[778,128],[789,115],[790,97],[790,125]]
 const rayos=new window.pruebaRayos()
 const candidatos=[]
 scene.traverseVisible(o=>{if(o.isMesh&&o.material?.visible!==false)candidatos.push(o)})
 const r=v=>+v.toFixed(5),v=p=>[r(p.x),r(-p.z),r(p.y)]
 const lecturas=[]
 for(const [x,y] of pts){
   rayos.setFromCamera({x:(x-640)/640,y:(360-y)/360},cam)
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
