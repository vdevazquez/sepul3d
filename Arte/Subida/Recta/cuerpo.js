// Las dos escenas se reconstruyen con las mismas lecturas del mundo y la misma escala.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {persona,detalleFiguras,sueloVisual}from'./figuras.js'
import {situar}from'./pisadas.js'
import {World,spawn,bearing,C}from'./motor.js'
const id=s=>document.getElementById(s)
const lienzo=id('lienzo'),panel=id('pantalla'),estado=id('estado')
const opt=new URLSearchParams(location.search)
const control=opt.has('comprobar')
const texto=(v,n=1)=>v.toFixed(n).replace('.',',')
const signo=a=>Math.min(1,Math.max(0,a))
const fallo=err=>{window.falloCuerpo=String(err);console.error(err);estado.hidden=false;estado.textContent='No se ha podido abrir el ensayo. '+(err.message||'Comprueba que WebGL 2 esté disponible.')}
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const S={dir:1,ritmo:'andar',vista:'perfil',factor:1,i:0,anda:false,ocupado:true}
const pruebas={three:T.REVISION,muestras:C.simulacionHz,hardware:'',registros:{},pendiente:true}
const datos=new Map()
const ejeAlto=escaleraAlta(eje,m,taller)
const {direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
const centro=(m.s_superior+m.s_inferior)/2,z0=(m.z_superior+m.z_inferior)/2
const [cx,cy]=ejeAlto.mundo(centro,0)
const mundo=new T.Matrix4().makeBasis(V(a,0,-b),V(0,1,0),V(-c,0,d)).setPosition(cx,z0,-cy).invert()
const a0=86.65,a1=92.47,delante=-.385,detras=1.28
let visor,camara,ambitos,actual,ultimo=0,fraccion=0,pendiente=false,medida=0
const etapas=['continuo','ensayo']
const rigidos=(geo,color)=>new T.Mesh(geo,new T.MeshStandardMaterial({color,roughness:.89,metalness:0,side:T.DoubleSide}))
const sonda=aproximar(ejeAlto,[cx,cy],ejeAlto.rumbo,0,(x,z)=>sueloVisual(ejeAlto.mundo(centro-z+m.k*x,-x)))
const cota=(t,e,n)=>n?sonda(-e,centro-t-m.k*e):sueloVisual(ejeAlto.mundo(t,e))
const vertex=(t,e,z)=>[t+m.k*e-centro,z-z0,-e]
const cantidad=(a,b,h)=>Math.max(1,Math.ceil((b-a)/h))
// La rasante continua se despliega en el mismo corte lateral que la hipótesis.
function piso(padre,t0,t1,n){
 const nu=cantidad(t0,t1,.024),nv=cantidad(delante,detras,.064)
 const xyz=[],caras=[],costado=[],borde=[]
 const paso=(u,v)=>u*(nv+1)+v
 const fondo=104.29
 for(let i=0;i<=nu;i++){
   const t=t0+(t1-t0)*i/nu
   for(let j=0;j<=nv;j++){
     const e=delante+(detras-delante)*j/nv,z=cota(t,e,n)
     xyz.push(...vertex(t,e,z))
     if(i&&j)caras.push(paso(i-1,j-1),paso(i,j-1),paso(i,j),paso(i-1,j-1),paso(i,j),paso(i-1,j))
     if(j===0){
        costado.push(...vertex(t,e,fondo),...vertex(t,e,z))
        if(i)borde.push(2*i-2,2*i,2*i+1,2*i-2,2*i+1,2*i-1)
     }
   }
 }
 function agregar(v,f,color){
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(v,3))
    g.setIndex(f);g.computeVertexNormals()
    const o=rigidos(g,color)
    o.receiveShadow=true;padre.add(o)
 }
 agregar(xyz,caras,n?0xc6bda8:0xaeb4aa)
 agregar(costado,borde,n?0x927c62:0x5d756f)
}
// El corte se abre en el sentido de extrusión de Recta_10.glb.
// Se mantienen T y Z de cada arista y la oblicuidad levantada en el proyecto.
async function peldaños(padre){
 const bin=Uint8Array.fromBase64?Uint8Array.fromBase64(n10):Uint8Array.from(atob(n10),x=>x.charCodeAt(0))
 const src=await new GLTFLoader().parseAsync(bin.buffer,'')
 let obj
 src.scene.updateMatrixWorld(true)
 src.scene.traverse(o=>{if(o.isMesh&&o.material.name.includes('Granito'))obj=o})
 if(!obj)throw Error('Falta el corte de diez módulos.')
 const geo=obj.geometry.clone(),p=geo.attributes.position,q=V()
 let error=0
 for(let i=0;i<p.count;i++){
   q.fromBufferAttribute(p,i).applyMatrix4(obj.matrixWorld)
   const {t,e}=ejeAlto.proyectar([q.x,-q.z])
   const y=e<0?delante:detras
   error=Math.max(error,Math.abs(e-(e<0?ejeAlto.emin:ejeAlto.emax)))
   p.setXYZ(i,...vertex(t,y,q.y))
 }
 if(error>.00002)throw Error('Cambió el sentido de corte del modelo.')
 pruebas.referencia={vertices:p.count,caras:geo.index.count/3,error_de_corte_m:error}
 geo.computeVertexNormals();geo.computeBoundingSphere()
 const o=new T.Mesh(geo,obj.material)
 o.castShadow=true;o.receiveShadow=true
 o.material.color.multiplyScalar(.84);o.material.roughness=.91
 padre.add(o)
 // La unión superior del GLB tiene 136 mm de meseta final.
 piso(padre,83.5,m.s_inferior-.00001,true)
 piso(padre,m.s_superior+.136,95.6,true)
 const z=104.689,base=new T.BoxGeometry(m.s_superior+.136-m.s_inferior,.50,detras-delante)
 const uno=rigidos(base,0x927c62)
 uno.position.set(.068,z-z0-.25,-(delante+detras)*.5)
 padre.add(uno)
}
function cuadricula(padre){
 const xyz=[]
 const v=(x0,y0,x1,y1)=>xyz.push(x0-centro,y0-z0,-1.62,x1-centro,y1-z0,-1.62)
 for(let i=80;i<103;i+=.5)v(i,101,i,114)
 for(let i=101;i<114;i+=.5)v(80,i,103,i)
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 padre.add(new T.LineSegments(g,new T.LineBasicMaterial({color:0x43615f,opacity:.115,transparent:true})))
}
function figura(dibujo){
 const raiz=persona('elvira'),nodos=[],muslos=[],tibias=[]
 if(dibujo)detalleFiguras(raiz,true)
 raiz.traverse(v=>{
    nodos.push(v)
    if(v.name==='Muslo cubierto')muslos.push(v)
    if(v.name==='Pierna y caña')tibias.push(v)
    if(dibujo){
      v.matrixAutoUpdate=false
      if(v.isMesh){v.castShadow=true;v.receiveShadow=true;v.frustumCulled=false}
    }
 })
 const falda=raiz.getObjectByName('Saya y bajos').geometry.attributes.position
 const ojo=raiz.getObjectByName('Cabeza y tocado').geometry.attributes.hilo
 const parpados=[]
 if(ojo)for(let i=0;i<ojo.count;i++)if([8,18].includes(Math.round(ojo.getW(i))%32))parpados.push(i)
 return {raiz,nodos,falda,ojo,parpados,muslos,tibias}
}
function recordar(f){
 const matrices=new Float64Array(16*f.nodos.length)
 for(const [i,n]of f.nodos.entries())n.matrix.toArray(matrices,16*i)
 const contactos=[],angulos=[]
 for(const [i,pie]of f.raiz.userData.apoyos.entries()){
    const k=f.tibias[i].getWorldPosition(V()),t=V(0,.087,0).applyMatrix4(pie.matrixWorld)
    const c=f.muslos[i].getWorldPosition(V())
    angulos.push(k.clone().sub(c).angleTo(t.sub(k))*180/Math.PI)
    contactos.push((pie.userData.despeje??pie.userData.vuelo??0)<=1.e-6)
 }
 return {matrices,tejido:f.falda.array.slice(),parpado:f.parpados.length?f.ojo.getW(f.parpados[0])%1:0,contactos,angulos}
}
function mostrar(f,r){
 for(const [i,n]of f.nodos.entries()){
   n.matrix.fromArray(r.matrices,16*i)
   n.matrixWorldNeedsUpdate=true
 }
 f.falda.array.set(r.tejido);f.falda.needsUpdate=true
 if(f.parpados.length){
    for(const i of f.parpados)f.ojo.setW(i,Math.round(f.ojo.getW(i))+r.parpado)
    f.ojo.needsUpdate=true
 }
}
async function sala(segundo){
 const escena=new T.Scene()
 const papel=segundo?0xe7ddc9:0xd9e1d8
 escena.background=new T.Color(papel)
 const luz=new T.HemisphereLight(0xfffcf4,0xd4c1a2,1.56)
 const sol=new T.DirectionalLight(0xfff0d7,2.52)
 sol.castShadow=true
 sol.shadow.camera.left=sol.shadow.camera.bottom=-4.5
 sol.shadow.camera.right=sol.shadow.camera.top=4.5
 sol.shadow.camera.near=.15;sol.shadow.camera.far=25
 sol.shadow.mapSize.set(1024,1024);sol.shadow.bias=-.00014;sol.shadow.normalBias=.007
 sol.position.set(1.7,6,3.8)
 const rebote=new T.DirectionalLight(0xc9d8ec,.65)
 rebote.position.set(-5,2,-3)
 escena.add(luz,sol,sol.target,rebote)
 cuadricula(escena)
 if(segundo)await peldaños(escena)
 else piso(escena,83.5,95.6,false)
 const actor=figura(true),base=new T.Group()
 base.matrixAutoUpdate=false;base.matrix.copy(mundo)
 base.add(actor.raiz);escena.add(base)
 return {escena,actor}
}
function muestrear(w,figuras){
 const {a,p,t}=w.data
 const info=ejeAlto.proyectar(p),poses=[]
 let base
 for(const [i,f] of figuras.entries()){
    const libre=situar(f.raiz,p,a)
    if(i===0)base=f.raiz.position.y
    const suelo=i===0?libre:aproximar(ejeAlto,p,a,base,libre)
    f.raiz.userData.lab=!!w.data.lab;f.raiz.userData.mando=w.mando
    f.raiz.userData.animate(t,w.speed,0,false,suelo)
    f.raiz.updateMatrixWorld(true)
    if(f.raiz.position.y!==base||f.raiz.position.x!==p[0]||f.raiz.position.z!==-p[1])throw Error('Divergencia de raíz')
    poses.push(recordar(f))
 }
 return {poses,base,t,s:info.s,v:w.speed}
}
async function recorrido(dir,ritmo){
 const clave=dir+'_'+ritmo
 if(datos.has(clave))return datos.get(clave)
 const origen=dir===1?a0:a1,meta=dir===1?a1:a0
 const p=ejeAlto.mundo(origen,0),q=ejeAlto.mundo(meta,0)
 const st=spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=bearing(p,q)
 const w=new World(st)
 if(!w.configure(false,true))throw Error('No se puede ocupar el punto de origen.')
 const figuras=[figura(false),figura(false)]
 const serie=[],inicio=performance.now()
 let max=0
 for(let i=0;i<1200;i++){
   w.step(1/C.simulacionHz,{y:1,run:ritmo==='correr'})
   const frame=muestrear(w,figuras)
   serie.push(frame)
   if(frame.s>=88.198749&&frame.s<=91.120293)max=Math.max(max,frame.v)
   if((meta-frame.s)*dir<=0)break
   if((i%75)===74){
      estado.textContent='Preparando el recorrido · '+texto(100*signo((frame.s-origen)/(meta-origen)),0)+' %'
      await new Promise(resolve=>requestAnimationFrame(resolve))
   }
 }
 if(serie.length>=1200)throw Error('No se alcanza la salida.')
 datos.set(clave,serie)
 pruebas.registros[clave]={poses:serie.length,inicio:serie[0].s,fin:serie.at(-1).s,velocidad_en_tramo:max,ms:performance.now()-inicio}
 return serie
}
function elegirCamara(f,aspecto){
 const botas=S.vista==='botas',volumen=S.vista==='volumen'
 const alto=botas?Math.max(1.24,1.48/aspecto):Math.max(2.94,2.76/aspecto)
 const ancho=alto*aspecto
 camara.left=-ancho*.5;camara.right=ancho*.5;camara.top=alto*.5;camara.bottom=-alto*.5
 const objetivo=V(f.s-centro+S.dir*(botas?.018:.032),f.base-z0+(botas?.26:.86),0)
 const desplaza=volumen?V(4.2*S.dir,2.6,6.6):V(0,botas?.37:.69,7)
 camara.position.copy(objetivo).add(desplaza);camara.lookAt(objetivo);camara.updateProjectionMatrix()
 return ancho
}
const contacto=q=>q[0]&&q[1]?'Doble apoyo':q[0]?'Apoyo izquierdo':q[1]?'Apoyo derecho':'Cambio de apoyo'
function dibujar(){
 if(!actual||S.ocupado)return
 const f=actual[S.i]
 const w=lienzo.clientWidth,h=lienzo.clientHeight
 const vertical=matchMedia('(max-width:660px)').matches
 const ancho=vertical?w:Math.floor(w*.5),alto=vertical?Math.floor(h*.5):h
 if(w<1||h<1)return
 if(visor.domElement.width!==Math.floor(w*visor.getPixelRatio())||visor.domElement.height!==Math.floor(h*visor.getPixelRatio()))visor.setSize(w,h,false)
 const antes=performance.now(),u=elegirCamara(f,ancho/alto)
 let dibujos=0,triangulos=0
 visor.setScissorTest(true)
 for(const [j,{escena,actor}]of ambitos.entries()){
    const x=vertical?0:j*ancho,y=vertical?(1-j)*alto:0
    visor.setViewport(x,y,ancho,alto)
    visor.setScissor(x,y,ancho,alto)
    const pose=f.poses[j]
    mostrar(actor,pose)
    visor.render(escena,camara)
    dibujos+=visor.info.render.calls;triangulos+=visor.info.render.triangles
    id('contacto'+j).textContent=contacto(pose.contactos)
    id('rodilla'+j).textContent='Flexión máx. '+texto(Math.max(...pose.angulos),0)+'°'
 }
 visor.setScissorTest(false)
 document.querySelectorAll('.escala').forEach(e=>e.style.width=(.5*ancho/u)+'px')
 id('posicion').textContent=texto(f.s,2)+' m'
 id('reloj').textContent=texto(f.t,2)+' s'
 id('avance').textContent=texto(f.v,2)+' m/s'
 id('tiempo').value=S.i
 pruebas.vista={...S,poses:actual.length,s:f.s,t:f.t,vel:f.v,w,h,ancho,alto,vertical,dibujos,triangulos,escala50cm:.5*ancho/u,envio_ms:performance.now()-antes,
   rodillas:f.poses.map(x=>x.angulos),apoyos:f.poses.map(x=>x.contactos)}
 pruebas.pendiente=false
}
function pintar(){
 if(pendiente)return
 pendiente=true
 requestAnimationFrame(()=>{pendiente=false;dibujar()})
}
function titulo(){
 for(const k of ['dir','ritmo','vista','factor'])for(const b of document.querySelectorAll('[data-'+k+']'))b.setAttribute('aria-pressed',String(String(S[k])===b.dataset[k]||+b.dataset[k]===S[k]))
 id('reproducir').innerHTML=S.anda?'<span>Ⅱ</span>Pausa':'<span>▶</span>Reproducir'
}
function bucle(ahora){
 if(!S.anda||S.ocupado)return
 if(ultimo)fraccion+=Math.min(.15,(ahora-ultimo)/1000)*C.simulacionHz*S.factor
 ultimo=ahora
 if(fraccion>=1){
   S.i=Math.min(actual.length-1,S.i+Math.floor(fraccion))
   fraccion%=1
   dibujar()
 }
 if(S.i>=actual.length-1)pausar()
 else medida=requestAnimationFrame(bucle)
}
function pausar(){
 S.anda=false;ultimo=0;fraccion=0
 cancelAnimationFrame(medida);titulo()
}
function alternar(){
 if(S.ocupado)return
 if(S.anda){pausar();return}
 if(S.i===actual.length-1)S.i=0
 S.anda=true;ultimo=0;titulo();medida=requestAnimationFrame(bucle)
}
function colocar(i){
 if(S.ocupado)return
 pausar();S.i=Math.min(actual.length-1,Math.max(0,Math.round(i)));pintar()
}
function perfil(){
 const puntos=[[],[]]
 const f=y=>28-(y-105.02)*10.25
 for(let i=0;i<actual.length;i++){
    const {s,base}=actual[i],x=400*i/(actual.length-1)
    puntos[0].push([x,f(base)]);puntos[1].push([x,f(cota(s,0,true))])
 }
 for(let j=0;j<2;j++)id(j?'perfilN':'perfil').setAttribute('d',puntos[j].map(([x,y],i)=>(i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1)).join(' '))
}
async function cambio(dir,ritmo,punto){
 pausar()
 S.ocupado=true;pruebas.pendiente=true
 S.dir=dir;S.ritmo=ritmo
 estado.hidden=false;estado.textContent='Preparando el recorrido…'
 for(const b of document.querySelectorAll('button,input'))b.disabled=true
 titulo()
 actual=await recorrido(dir,ritmo)
 id('tiempo').max=actual.length-1
 const objetivo=punto??(dir>0?89.584:89.777)
 S.i=actual.reduce((j,r,i)=>Math.abs(r.s-objetivo)<Math.abs(actual[j].s-objetivo)?i:j,0)
 perfil();S.ocupado=false;estado.hidden=true
 for(const b of document.querySelectorAll('button,input'))b.disabled=false
 dibujar()
}
function botones(){
 id('tiempo').addEventListener('input',e=>colocar(+e.target.value))
 id('reproducir').onclick=alternar
 for(const b of document.querySelectorAll('[data-dir]'))b.onclick=()=>cambio(+b.dataset.dir,S.ritmo,actual[S.i].s).catch(fallo)
 for(const b of document.querySelectorAll('[data-ritmo]'))b.onclick=()=>cambio(S.dir,b.dataset.ritmo,actual[S.i].s).catch(fallo)
 for(const b of document.querySelectorAll('[data-vista]'))b.onclick=()=>{S.vista=b.dataset.vista;titulo();pintar()}
 for(const b of document.querySelectorAll('[data-factor]'))b.onclick=()=>{S.factor=+b.dataset.factor;titulo();pintar()}
 id('criterio').onclick=()=>{pausar();id('ayuda').showModal()}
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pausar()})
 window.addEventListener('keydown',e=>{
   if(S.ocupado||id('ayuda').open||e.altKey||e.ctrlKey||e.metaKey)return
   if(e.code==='Space'){e.preventDefault();if(!e.repeat)alternar();return}
   if(['ArrowRight','ArrowLeft','Home','End'].includes(e.code)){
     e.preventDefault()
     colocar(e.code==='Home'?0:e.code==='End'?actual.length-1:S.i+(e.shiftKey?10:1)*(e.code==='ArrowRight'?1:-1))
   }
 })
 new ResizeObserver(pintar).observe(panel)
}
async function iniciar(){
 if(C.simulacionHz!==60)throw Error('Revisar el paso fijo antes de reproducir.')
 if(new URLSearchParams(location.search).has('mdt05'))throw Error('Abrir el archivo sin el modo MDT05.')
 visor=new T.WebGLRenderer({canvas:lienzo,alpha:false,antialias:!opt.has('sinMSAA'),preserveDrawingBuffer:control})
 visor.setPixelRatio(Math.min(1.5,devicePixelRatio))
 visor.shadowMap.enabled=true;visor.shadowMap.type=T.PCFShadowMap
 const gl=visor.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
 pruebas.hardware=info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)
 pruebas.antialias=gl.getContextAttributes().antialias
 camara=new T.OrthographicCamera(-1,1,1,-1,.1,80)
 ambitos=await Promise.all([sala(false),sala(true)])
 botones()
 if(control)window.estudioCuerpo={pruebas,colocar,cambio,pausar,
   leer:()=>actual.map((f,i)=>[i,f.s,f.base,f.v,...f.poses.flatMap(p=>[...p.angulos,...p.contactos.map(Number)])]),
   comprobar:()=>{
      const reloj=performance.now()
      dibujar();gl.finish()
      return {ms:performance.now()-reloj,error:gl.getError(),vista:pruebas.vista}
   }
 }
 await cambio(1,'andar')
}
iniciar().catch(fallo)
