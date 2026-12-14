"""Dos vistas de una copia de la escena, sin guardar ni modificar el archivo .blend."""
from pathlib import Path
import bpy,hashlib,os,json,sys
import numpy as np
sys.dont_write_bytecode=True
raiz=Path(__file__).resolve().parent
hasharchivo=lambda r:hashlib.sha256(Path(r).read_bytes()).hexdigest()
fuente=Path(bpy.data.filepath)
referencia=hasharchivo(fuente)
esc=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=esc
etiqueta=os.environ.get('OPTICA','C91')
esc.camera=next(c for c in esc.objects if c.name.startswith(('C91' if etiqueta=='C91P' else etiqueta)+' ·'))
if etiqueta=='C91P':
    # Misma posición, focal y rumbo. Inclinación de −9° para comprobar el suelo.
    import math
    esc.camera.rotation_euler.x=math.radians(81.)
cfg=esc.render
cfg.resolution_percentage=int(os.environ.get('PORCENTAJE',75))
cfg.resolution_x,cfg.resolution_y=map(int,esc.camera.get('formato','1440 × 900').split(' × '))
cfg.threads=max(1,int(os.environ.get('HILOS',1)))
cfg.use_persistent_data=True;cfg.use_compositing=True
esc.cycles.samples=int(os.environ.get('MUESTRAS',4))
demfile=raiz.parents[2]/'Nube/suelo2025.json'
dat=raiz/'Nodos_prueba.json'
ensayo=json.loads(dat.read_text('utf8'))
assert hasharchivo(demfile)==ensayo['sha256_suelo_base']
suelo=np.array(json.loads(demfile.read_text('utf8')))
dg=np.zeros_like(suelo)
for i,j,z,h in ensayo['nodos']:
    assert abs(suelo[i,j]-z)<1.e-6
    dg[i,j]=h-z
sal=dict(escena_sha256=referencia,nodos_sha256=hasharchivo(dat),bpy=bpy.app.version_string,camara=esc.camera.name,
      posicion=list(esc.camera.location),angulo=list(esc.camera.rotation_euler),sensor=esc.camera.data.sensor_width,focal=esc.camera.data.lens,
      nota='Vista de control con cámara fija. En la segunda toma se elevan vértices del terreno según el ensayo de 2018. Ambas tomas se emiten en memoria sin guardar el .blend.',
      porcentaje=cfg.resolution_percentage,samples=esc.cycles.samples,cambios=[],archivos={})
def render(nombre):
    path=raiz/(etiqueta+'_'+nombre+'.png')
    cfg.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    sal['archivos'][path.name]=hasharchivo(path)
def mover(obj):
    m=obj.data
    xyz=np.empty((len(m.vertices),3),dtype=np.float32)
    m.vertices.foreach_get('co',xyz.ravel())
    assert np.max(abs(np.array(obj.matrix_world)-np.eye(4)))<1.e-6
    x,y,z=xyz.T
    g=(x>-61.)&(x<-33.)&(y>-58.)&(y<-46.)
    if not g.any():return 0
    i=np.flatnonzero(g)
    a=(152.5-y[g].astype(float))*2;b=(152.5+x[g].astype(float))*2
    I,J=np.floor(a).astype(int),np.floor(b).astype(int);u=a-I;v=b-J
    def muestras(c):
        return np.where(u+v<=1,(1-u-v)*c[I,J]+u*c[I+1,J]+v*c[I,J+1],(u+v-1)*c[I+1,J+1]+(1-u)*c[I,J+1]+(1-v)*c[I+1,J])
    dz=muestras(dg)
    k=abs(dz)>1.e-7
    if not k.any():return 0
    base=muestras(suelo)
    assert max(abs(z[i[k]]-base[k]))<.008
    z[i[k]]+=dz[k]
    m.vertices.foreach_set('co',xyz.ravel())
    m.update()
    sal['cambios'].append(dict(objeto=obj.name,n=int(k.sum()),maximo_m=round(float(dz.max()),6),minimo_m=round(float(dz.min()),6)))
    return int(k.sum())
act=next(o for o in esc.objects if o.name.startswith('Rasante de ensayo · 2025'))
print('Óptica',esc.camera.name,flush=True)
estrecha=os.environ.get('ESTRECHA')=='1'
solo_grupo=estrecha or os.environ.get('CONJUNTO')=='1'
grupo='Estrecha'if estrecha else 'Conjunto'
if not solo_grupo:render('Antes')
n=mover(act)
assert n==len(ensayo['nodos']),(n,len(ensayo['nodos']))
for o in esc.objects:
    if o.type=='MESH'and 'Solo gráfico' in str(o.get('uso','')):mover(o)
bpy.context.view_layer.update()
if not solo_grupo:render('Ensayo')
if solo_grupo or etiqueta=='C91P':
    adicional=raiz.parents[2]/'Geometria/Portales/Ladera'/('Nodos_estrecha.json'if estrecha else 'Nodos_prueba.json')
    pasos=json.loads(adicional.read_text('utf8'))
    assert pasos['sha256_suelo_base']==ensayo['sha256_suelo_base']
    sal['esquina_sha256']=hasharchivo(adicional)
    sal['nota_esquina']=f"Prueba del encuentro con otros {len(pasos['nodos'])} nodos en el contacto suroeste. Descenso interior provisional, pendiente de comprobar la contención."
    comprobar=set((i,j)for i,j,_,_ in ensayo['nodos'])
    dg[:]=0.
    for i,j,z,h in pasos['nodos']:
        assert (i,j)not in comprobar
        assert abs(suelo[i,j]-z)<1.e-6
        dg[i,j]=h-z
    assert mover(act)==len(pasos['nodos'])
    for o in esc.objects:
        if o.type=='MESH'and 'Solo gráfico' in str(o.get('uso','')):mover(o)
    bpy.context.view_layer.update()
    render(grupo)
assert referencia==hasharchivo(fuente)
(raiz/(etiqueta+('_'+grupo if solo_grupo else '')+'.json')).write_text(json.dumps(sal,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
