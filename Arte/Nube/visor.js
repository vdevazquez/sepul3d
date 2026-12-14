import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import nube from './puntos.xyzc'
import calles from '../../BaseOriginal/Base_Sepulveda/Calles_OSM.json'
const $=q=>document.getElementById(q)
const raw=Uint8Array.from(atob(nube),c=>c.charCodeAt(0)),xyz=new Int16Array(raw.buffer),n=raw.length/10
const renderer=new T.WebGLRenderer({antialias:true}),scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,1400)
scene.background=new T.Color(0x102326)
$('stage').appendChild(renderer.domElement)
const controls=new OrbitControls(camera,renderer.domElement)
controls.minZoom=.42;controls.maxZoom=9;controls.maxPolarAngle=Math.PI*.489
controls.screenSpacePanning=false
const positions=new Float32Array(3*n),natural=new Float32Array(3*n),classes=new Float32Array(3*n),cls=new Float32Array(n)
const colors=[0xb3ada0,0xaaa49c,0xefd6a1,0x9faa54,0x4cbd7d,0x228265,0xc8724a].map(q=>new T.Color(q)),col=new T.Color()
let x=0,y=0,z=0
for(let i=0;i<n;i++){
 x+=xyz[i];y+=xyz[i+n];z+=xyz[i+2*n]
 positions.set([x/100,z/100,-y/100],i*3)
 const c=raw[9*n+i]
 col.setRGB(raw[6*n+i]/255,raw[7*n+i]/255,raw[8*n+i]/255,T.SRGBColorSpace)
 natural.set(col.toArray(),i*3);cls[i]=c
 col.copy(colors[c]||colors[1]).multiplyScalar(.7+raw[6*n+i]/480)
 classes.set(col.toArray(),i*3)
}
const g=new T.BufferGeometry()
for(const [k,v] of Object.entries({position:positions,color:natural,classification:cls,category:classes}))g.setAttribute(k,new T.BufferAttribute(v,k==='classification'?1:3))
const mat=new T.ShaderMaterial({vertexColors:true,uniforms:{scale:{value:1},mode:{value:0},only:{value:0},limit:{value:180}},
 vertexShader:`attribute float classification;
 attribute vec3 category;
 varying vec3 c;
 uniform float scale,mode,only,limit;
 void main(){
 c=mix(color,category,mode);
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
 if((only>0.&&classification!=only)||position.y>limit) gl_Position=vec4(3.,3.,3.,1.);
 gl_PointSize=scale;
 }`,
 fragmentShader:`varying vec3 c;
 void main(){vec2 v=gl_PointCoord-.5;if(length(v)>.5)discard;gl_FragColor=vec4(c*(1.12-.69*length(v)),1.);
 #include <colorspace_fragment>
 }`
})
const cloud=new T.Points(g,mat);scene.add(cloud)
const guide=new T.Group();scene.add(guide)
for(let [name,t,pts,b,tun,id] of calles){
 if(!['292739224','32451203','32451172','31729919','292662915'].includes(id))continue
 if(id==='31729919')pts=pts.slice(0,6)
 const mesh=new T.Line(new T.BufferGeometry().setFromPoints(pts.map(([x,y])=>new T.Vector3(x,77,-y))),new T.LineBasicMaterial({color:t==='steps'?0xfb8642:0xfff1cd,depthTest:false,transparent:true}))
 mesh.renderOrder=10;guide.add(mesh)
}
guide.visible=false
function render(){
 mat.uniforms.scale.value=Math.max(1.25,Number($('size').value)*renderer.domElement.height*camera.zoom/(camera.top-camera.bottom))
 renderer.render(scene,camera)
 $('bar').style.width=10*renderer.domElement.clientHeight*camera.zoom/(camera.top-camera.bottom)+'px'
}
function resize(){
 let {clientWidth:w,clientHeight:h}=$('stage')
 renderer.setPixelRatio(Math.min(1.65,devicePixelRatio));renderer.setSize(w,h)
 camera.left=-82*w/h;camera.right=82*w/h;camera.top=82;camera.bottom=-82;camera.updateProjectionMatrix();render()
}
const views={
 'Casco':[4,24,85,1.04,118,200,179],
 'Trigo':[27,-37,80,3.8,84,150,155],
 'Castillo':[46,-18,86,3.7,210,120,56],
 'Barbacana':[31,31,80,1.92,196,160,119],
 'Azogue':[0,76,80,4.35,176,149,79],
 'Museo':[-19,110,87,3.1,-110,148,180],
 'Subida':[-23,20,97,1.8,40,161,205],
 'El Salvador':[-80,55,111,3.0,170,148,96]
}
function select(name){
 const [x,y,z,zoom,x0,y0,z0]=views[name]
 controls.target.set(x,z,-y);camera.position.copy(controls.target).add(new T.Vector3(x0,y0,z0));camera.zoom=zoom;camera.updateProjectionMatrix();controls.update();render()
 for(const b of document.querySelectorAll('button[data-k]'))b.classList.toggle('on',b.dataset.k===name)
 $('name').textContent=name
}
for(const k in views){
 const b=document.createElement('button');b.textContent=k;b.dataset.k=k;b.onclick=()=>select(k);$('views').appendChild(b)
}
$('top').onclick=()=>{camera.position.copy(controls.target).add(new T.Vector3(0,280,.01));controls.update();render()}
$('size').oninput=render
$('clip').oninput=e=>{mat.uniforms.limit.value=Number(e.target.value)-900;$('level').textContent=e.target.value+' m';render()}
$('only').onchange=e=>{mat.uniforms.only.value=+e.target.value;render()}
$('mode').onchange=e=>{mat.uniforms.mode.value=+e.target.checked;render()}
$('route').onchange=e=>{guide.visible=e.target.checked;render()}
controls.addEventListener('change',render)
const caster=new T.Raycaster(),marker=new T.Mesh(new T.SphereGeometry(.21,10,8),new T.MeshBasicMaterial({color:0xffe729,depthTest:false,transparent:true}))
marker.renderOrder=11;scene.add(marker);marker.visible=false
let previous,drag
renderer.domElement.onpointerdown=e=>drag=[e.clientX,e.clientY]
renderer.domElement.onclick=e=>{
 if(!drag||Math.hypot(e.clientX-drag[0],e.clientY-drag[1])>4)return
 const b=renderer.domElement.getBoundingClientRect()
 caster.params.Points.threshold=Math.max(Number($("size").value)*.62,.65/camera.zoom)
 caster.setFromCamera({x:(e.clientX-b.left)*2/b.width-1,y:1-(e.clientY-b.top)*2/b.height},camera)
 const r=caster.intersectObject(cloud).find(t=>positions[t.index*3+1]<=mat.uniforms.limit.value&&(!mat.uniforms.only.value||cls[t.index]===mat.uniforms.only.value))
 if(!r)return
 const p=new T.Vector3().fromBufferAttribute(g.attributes.position,r.index)
 $('point').textContent=(p.x+437250).toFixed(2)+' E · '+(4572050-p.z).toFixed(2)+' N · '+(p.y+900).toFixed(2)+' m · Clase '+cls[r.index]+(previous?' · ΔZ '+(p.y-previous.y).toFixed(2)+' m · Planta '+Math.hypot(p.x-previous.x,p.z-previous.z).toFixed(2)+' m':'')
 previous=p;marker.position.copy(p);marker.visible=true;render()
}
$('total').textContent=n.toLocaleString('es-ES')+' retornos · EPSG 25830'
window.onresize=resize;resize();select('Casco')
