"""Variante de estudio de la cota del alero de F0542-00-029.
Conserva el alzado inferior y las mallas del Castillo. No incorpora imágenes.
Se ejecuta desde Blender con el modelo y las fuentes de la revisión inicial presentes.
"""
from pathlib import Path
import sys,json,hashlib,runpy
import bpy
out=Path(__file__).parent.resolve()
extremos='--cable' in sys.argv
enrasada='--enrasada' in sys.argv or extremos
lectura='--fachada' in sys.argv or enrasada
teja='--sin-tejas' not in sys.argv and not lectura
clave='Castillo29G' if extremos else 'Castillo29F' if enrasada else 'Castillo29D' if lectura else 'Castillo29' if teja else 'Castillo29C'
sys.path.insert(0,str(out))
geom=out.parent
sys.path.insert(0,str(geom))
sys.dont_write_bytecode=True
import taller
from Castillo import mamposteria
read=taller.read
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
control=out/'Control'
archivos={'modelo_castillo.py':control/'Castillo.py'}
archivos.update({'Castillo_ensayo.'+e:control/('Castillo.'+e)for e in ('blend','glb','json')})
prior={k:sha(p)for k,p in archivos.items()}
assert prior['Castillo_ensayo.glb'].startswith('babda453')
old_write=taller.write
old_class=mamposteria.Castillo
old_apply=mamposteria.aplicar
class Revision(old_class):
    """Solo altera la transformación de las piezas de coronación del paño lateral."""
    def _talud(self,mapper):
        w=mapper.__globals__['w']
        def nuevo(pt):
            u,v,h=pt
            z=87.800+.051*u/w
            y=mapper(pt)
            if h>=8.905:
                # Dos tramos de pendiente local hacia la plaza. Unión en el plano exterior.
                y.z=z+.003+(.185-v)*(.29452+(.22036-.29452)*u/w)
            elif h>8.6:
                y.z=z+h-8.89
            return y
        return nuevo
    def prism(self,P,Q,color,tag='Piedra',mapper=None):
        if lectura and getattr(mapper,'__name__','')=='facade':return
        super().prism(P,Q,color,tag,mapper)
    def box(self,x0,x1,y0,y1,z0,z1,color,tag='Piedra',mapper=None):
        if lectura and getattr(mapper,'__name__','')=='facade' and z0<8.69:return
        if getattr(mapper,'__name__','')=='facade' and z1>=8.69:
            f=self._talud(mapper)
            def corr(p):
                # La fábrica bajo el remate debe llegar a la teja sin invadir su coronación.
                v=f(p)
                if p[2]>=8.905:v.z-=.043
                return v
            mapper=corr
        super().box(x0,x1,y0,y1,z0,z1,color,tag,mapper)
    def cyl(self,a,b,r,color,tag='Metal',res=8,r2=None,mapper=None):
        if lectura and getattr(mapper,'__name__','')=='facade' and min(a[2],b[2])<8.68:return
        if getattr(mapper,'__name__','')=='facade' and a[2]>8.68 and b[2]>8.68:
            if not teja and tag=='Teja':return
            mapper=self._talud(mapper)
        super().cyl(a,b,r,color,tag,res,r2,mapper)
def capture(s,m,info):
    assert isinstance(m,Revision)
    m.reference+=' · Prueba independiente del alero de F0542-00-029 junto a F0542-00-030.'
    if lectura:
        from pano_regidor import lateral
        m.reference+=' · Restitución de /29 por lecturas en 2016, 2018 y 2025. CC BY-SA 4.0, ver Frente29.json y guías de fuentes.'
        info['frente_29']=lateral(m,enrasada=enrasada,terminaciones=extremos)
    m.finish(bpy.data.collections['01 · Modelo provisional'])
    if enrasada:
        from mathutils import Vector
        obj=next(o for o in m.objs if o.name.endswith(' · Mampostería clara'))
        mesh=obj.data
        uv=mesh.uv_layers.active
        # Se continúa el desarrollo de /30 más allá de la esquina de la bajante.
        p30,a,b=Vector((33.98,-32.56)),Vector((39.53,-28.32)),Vector((47.35,-20.64))
        t=(b-a).normalized()
        n=Vector((t.y,-t.x,0))
        inicial=(a-Vector((41,-33))).dot((a-p30).normalized())
        caras=0
        for f in mesh.polygons:
            if f.normal.dot(n)>.99995:
                caras+=1
                for ll in f.loop_indices:
                    p=mesh.vertices[mesh.loops[ll].vertex_index].co+m.center
                    uv.data[ll].uv=(inicial+(p.xy-a).dot(t),p.z-80)
        assert caras
        obj['coordenadas_mamposteria']='Continuidad en abscisa con la esquina de 0542/30. V en metros, Z menos 80 m.'
        info['material_29']='Mampostería clara · Castillo_ensayo en 0542/29. U en metros a partir del desarrollo de /30, V en Blender igual a Z menos 80 m. El resto del Castillo conserva la caliza original.'
    m.name=clave
    taller.root=out
    try:sizes=m.export()
    finally:taller.root=geom
    assert sizes['primitivas']==(9 if enrasada else 8)
    if lectura:assert 52544<sizes['triangulos']<60000
    else:assert sizes['triangulos']==(53720 if teja else 53720-49*24)
    if not teja:info.update(retirados='49 remates exteriores de teja de /29. La teja se entrega en la variante C de la cubierta de 0542. Las medidas del canalón se mantienen.')
    for key in ['perfil','retranqueo']:
        if key in info:info[key]='../'+info[key]
    info.update(referencia=m.reference,malla=sizes,sha256_origen=prior,
        sha256_variante=sha(out/(clave+'.glb')),
        estado='Variante separada. No cargar con Castillo_ensayo. Los huecos son los de la hipótesis previa. Alero sin comprobación exterior.',
        remate={'id':'F0542-00-029','fuente':'Ajuste de cubierta de 2025 en la esquina de la antigua cárcel. Ver créditos del vuelo y del lote de origen.',
                'sentido_xy_m':[[39.53,-28.32],[47.35,-20.64]],'eje_canalon_v_m':.18,'eje_canalon_z_m':[87.8,87.851],
                'eje_teja_v_m':.185,'eje_teja_z_m':[87.803,87.854],'radio_teja_m':.105,
                'pendiente_inicial_final':[-.29452,-.22036]})
    if lectura:
        info['estado']='Variante de fachada '+('G' if extremos else 'F' if enrasada else 'D')+' para acompañar la cubierta de 0542 de EsquinaCarcel. Ensayo sin cambios de colisión, sustituye al Castillo de control solo para comparar.'
    (out/(clave+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(clave+'.blend')),compress=True)
try:
    taller.write=capture
    mamposteria.Castillo=Revision
    mamposteria.aplicar=lambda o:old_apply(o,control=control)
    content=runpy.run_path(str(control/'Castillo.py'))
finally:
    taller.write=old_write
    mamposteria.Castillo=old_class
    mamposteria.aplicar=old_apply
for im in bpy.data.images:
    if im.name.startswith('Caliza_')and im.packed_file:im.filepath_raw='//../../Luz/Caliza/'+im.name
    if im.name.startswith('Enrasada_')and im.packed_file:im.filepath_raw='//Control/'+im.name
assert Path(bpy.data.filepath)==out/(clave+'.blend')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
for k,v in prior.items():assert sha(archivos[k])==v
print('Variante completada. Ensayo de referencia intacto.')
