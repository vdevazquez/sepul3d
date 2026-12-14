"""Conserva las fachadas originales y retira las hileras de teja que se representan en otra pieza."""
from pathlib import Path
import runpy,math,sys,hashlib,json
import bpy
out=Path(__file__).resolve().parent
geom=out.parent
sys.path.insert(0,str(geom))
sys.dont_write_bytecode=True
import taller
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
control=out/'Control'
archivos={'modelo_carcel.py':control/'Carcel.py'}
archivos.update({'Carcel_ensayo.'+e:control/('Carcel.'+e)for e in ('blend','glb','json')})
archivos['Carcel.csv']=geom/'Carcel.csv'
prior={k:sha(p)for k,p in archivos.items()}
assert prior['Carcel_ensayo.glb'].startswith('5621bece')
retirar_541='--incluir-541' in sys.argv
enrasada='--enrasada' in sys.argv
caliza='--caliza' in sys.argv or enrasada
tipo='Mampostería clara' if enrasada else 'Mampostería'
ajustar='--moldura' in sys.argv or caliza
clave='Carcel31F' if enrasada else 'Carcel31E' if caliza else 'Carcel31D' if ajustar else 'Carcel31C'
assert not retirar_541,'La cubierta de 0541 se conserva en Casco'
variaciones=[]
original=taller.Model
escribir=taller.write
retrato=taller.read(geom/'control_carcel.json')['control_xy_por_indice']
lateral=math.dist(*retrato[:2])
filas={k:0 for k in ('542/31','542/32','542/33','541/5')}
class SinTeja(original):
    def box(self,x0,x1,y0,y1,z0,z1,color,tag='Piedra',mapper=None):
        code=next((x.cell_contents for x in self.map.__closure__ or () if isinstance(x.cell_contents,int)),None)
        if caliza and code in [0,2,3] and tag=='Piedra' and mapper is None:
            desde=lateral if code==0 else .002
            if y0==-.059 and y1==.024:
                # Queda el plano de relleno detrás de la cara de caliza. Se conserva
                # la misma secuencia de tonos en molduras, ventanas y cornisas.
                super().box(x0,x1,y0,y1,z0,z1,color,tag,mapper)
                super().box(desde,x1-.002,.022,.0335,79.18,z1-.004,taller.col('dfc9aa'),tipo,mapper)
                return
            if y0==.023 and .0249<y1<.0341 and x1>desde and z1>79.18:
                if x0<desde-.0001:super().box(x0,desde,y0,y1,z0,z1,color,tag,mapper)
                if z0<79.18-.0001:super().box(max(x0,desde),x1,y0,y1,z0,79.18,color,tag,mapper)
                return
        return super().box(x0,x1,y0,y1,z0,z1,color,tag,mapper)
    def plate(self,poly,y0,y1,color,tag='Piedra',mapper=None):
        if ajustar and y1 in (.183,.231) and 80.90<poly[0][1]<81.90 and mapper is None:
            code=next((x.cell_contents for x in self.map.__closure__ or () if isinstance(x.cell_contents,int)),None)
            if code==2:
                target=.067 if y1==.183 else .065
                variaciones.append((y1,target))
                y1=target
        super().plate(poly,y0,y1,color,tag,mapper)
    def cyl(self,a,b,r,color,tag='Metal',res=8,r2=None,mapper=None):
        if tag=='Teja' and abs(r-.076)<.00001 and abs(a[1]+.651)<.00001:
            # La llamada a variation se mantiene en el script original para
            # conservar la misma secuencia de tonos en el resto del edificio.
            d=self.map.__closure__
            j=next(item.cell_contents for item in d if isinstance(item.cell_contents,int))
            pieza={0:('542/33' if a[0]>=lateral else '541/5'),2:'542/32',3:'542/31'}.get(j)
            if pieza and (pieza!='541/5' or retirar_541):
                filas[pieza]+=1
                return
        return super().cyl(a,b,r,color,tag,res,r2,mapper)
def capture(s,m,info):
    assert isinstance(m,SinTeja)
    assert min(filas[k] for k in ('542/31','542/32','542/33'))>0
    m.finish(bpy.data.collections['01 · Modelo provisional'])
    if caliza:
        from mathutils import Vector
        P=list(map(Vector,retrato))
        obj=next(o for o in m.objs if o.name.endswith(' · '+tipo))
        mesh=obj.data
        uv=mesh.uv_layers.active
        # Un único desarrollo desde /33 hasta la esquina bajo el reloj de sol.
        final=(P[4]-Vector((41,-33))).dot((P[5]-P[4]).normalized())
        enc=[]
        for k in [3,2,0]:
            end=4 if k==3 else 3 if k==2 else 2
            t=(P[end]-P[k]).normalized()
            n=Vector((t.y,-t.x,0))
            enc.append((P[end],t,n,final))
            final-=(P[end]-P[k]).length
        for f in mesh.polygons:
            for a,t,n,fin in enc:
                if f.normal.dot(n)>.99995:
                    for ll in f.loop_indices:
                        p=mesh.vertices[mesh.loops[ll].vertex_index].co+m.center
                        uv.data[ll].uv=(fin+(p.xy-a).dot(t),p.z-80)
                    break
        obj['coordenadas_mamposteria']='Continuidad en abscisa hasta el eje de la esquina de 0542/30. V en metros, Z menos 80 m.'
    m.name=clave
    taller.root=out
    try:sizes=m.export()
    finally:taller.root=geom
    prev=taller.read(control/'Carcel.json')['malla']
    if caliza:
        from Castillo.mamposteria import aplicar
        assert sizes['primitivas']==8
        aplicar(obj,control=control)
        for mat in obj.data.materials:
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE':
                    assert node.image.packed_file
                    node.image.filepath_raw=('//Control/' if enrasada else '//../../Luz/Caliza/')+Path(node.image.filepath).name
        info['material']=tipo+' · Carcel_ensayo en el paño alto de 0542/31, 32 y 33. Se mantienen los cercos de sillar y el zócalo de 2016. Lectura provisional de Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0.'
    else:assert sizes['triangulos']==prev['triangulos']-20*sum(filas.values())
    info.update(malla=sizes,sha256_origen=prior,
        sha256_variante=sha(out/(clave+'.glb')),tramos_retirados=filas,
        separacion_541_542_m=lateral,estado='Estudio para sustituir hileras en una propuesta de cubierta posterior. Se conservan las tejas de 0539. Las fachadas y el arco ciego corresponden al estado previo.')
    if ajustar:
        assert len(variaciones)==12,len(variaciones)
        info.update(estado='Se conserva la bajante de 0542/31 y se reduce el resalto del arco ciego en 0542/32 para ensayar el contacto. La cubierta se estudia con EsquinaCarcel. Ver Alero31.json.',
                    piezas_arco_fondo_inicial_y_propuesto_m=variaciones)
    (out/(clave+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(clave+'.blend')),compress=True)
try:
    taller.Model=SinTeja
    taller.write=capture
    runpy.run_path(str(control/'Carcel.py'))
finally:
    taller.Model=original
    taller.write=escribir
for k,t in prior.items():assert sha(archivos[k])==t
print('Retirada de tejas en estudio',filas)
