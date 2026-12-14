"""Blender 4.3. Materiales comunes del estudio. Los RGB de fotografía están
en sRGB. Los dos mapas métricos y la modulación de los troncos son lineales.
"""
from pathlib import Path
import bpy,json
aqui=Path(__file__).resolve().parent
ign=aqui.parent/'Referencias/IGN'
class Material:
    def __init__(self,nombre,ui):
        m=self.mat=bpy.data.materials.new(nombre)
        m.use_nodes=True;m.diffuse_color=(*ui,1)
        self.n=m.node_tree.nodes;self.enlace=m.node_tree.links.new
        self.s=self.n.get('Principled BSDF')
        self.s.location=(1040,100)
        self.s.inputs['Roughness'].default_value=.9
        self.s.inputs['Specular IOR Level'].default_value=.23
        self.n.get('Material Output').location=(1370,100)
    def valor(self,i,q):
        if isinstance(q,bpy.types.NodeSocket):self.enlace(q,i)
        else:i.default_value=q
    def crear(self,t,titulo,x,y,*args):
        p=self.n.new('ShaderNode'+t)
        p.label=titulo;p.location=(x,y)
        for i,q in enumerate(args):
            if q is not None:self.valor(p.inputs[i],q)
        return p
    def foto(self,f,entrada,x,y,srgb=True,ext='REPEAT',interpolacion='Linear'):
        n=self.crear('TexImage',f.stem,x,y,entrada)
        n.image=bpy.data.images.load(str(f),check_existing=True)
        n.image.colorspace_settings.name='sRGB'if srgb else 'Non-Color'
        n.extension=ext;n.interpolation=interpolacion
        return n
    def calc(self,k,x,y,a,b=None):
        n=self.crear('Math',k,x,y,a,b)
        n.operation=k
        return n.outputs[0]
    def mezcla(self,k,e,f,p,c,x,y):
        n=self.crear('MixRGB',e,x,y,p,f,c);n.blend_type=k
        return n.outputs[0]
    def rango(self,a,b,t,n,x,y):
        node=self.crear('MapRange',n,x,y,t,a,b,0.,1.)
        node.interpolation_type='SMOOTHSTEP'
        return node.outputs[0]
    def escalar(self,a,n,x,y):
        q=self.crear('VectorMath','Nivel',x,y,a)
        q.operation='SCALE';q.inputs['Scale'].default_value=n
        return q.outputs[0]
    def atlas(self):
        pos=self.crear('NewGeometry','Lugar · E,N,Z',-2350,150).outputs['Position']
        sep=self.crear('SeparateXYZ','Este y norte',-2150,70,pos)
        dx,dy=sep.outputs[:2]
        norte=self.calc('GREATER_THAN',-1640,415,dy,0)
        este=self.calc('GREATER_THAN',-1640,253,dx,0)
        a=self.calc('ABSOLUTE',-1895,15,dx);b=self.calc('ABSOLUTE',-1895,-130,dy)
        borde=self.calc('MAXIMUM',-1671,41,a,b)
        def mapa(f,paso,x,y,reg):
            q=self.crear('VectorMath','Proyección de '+str(paso)+' m',-1330,reg,pos,(1/paso,1/paso,0),(.5-x/paso,.5-y/paso,0))
            q.operation='MULTIPLY_ADD'
            return self.foto(ign/f,q.outputs[0],-1110,reg,True,'EXTEND','Linear').outputs[0]
        tiles=[]
        for i in [1,-1]:
            p=[]
            for j in [-1,1]:
                sy=('N' if i>0 else 'S')+('O' if j<0 else 'E')
                p.append(mapa('Villa/'+sy+'3016.jpg',754,375*j,375*i,(2*i-j)*155+312))
            tiles.append(self.mezcla('MIX','IGN · corte este',p[0],este,p[1],-766,i*304+246))
        villa=self.mezcla('MIX','IGN · lado de 1500 m',tiles[1],norte,tiles[0],-498,254)
        casco=mapa('PNOA_2023_07_25cm.jpg',450,0,0,-475)
        campo=mapa('Villa/Campo2500.jpg',5000,0,0,-803)
        margen=self.rango(208,224.8,borde,'Unión del casco',-565,-431)
        villa=self.mezcla('MIX','Julio de 2023',casco,margen,villa,-260,81)
        margen=self.rango(745.25,747.5,borde,'Unión con el MDT05',-494,-634)
        return self.mezcla('MIX','Cauce y paramera',villa,margen,campo,-31,63)
    def relieve(self,h,f,d,rough=None):
        n=self.crear('Bump','Microrelieve óptico',791,-98)
        self.valor(n.inputs['Height'],h)
        self.valor(n.inputs['Strength'],f);self.valor(n.inputs['Distance'],d)
        self.valor(self.s.inputs['Normal'],n.outputs[0])
        if rough is not None:self.valor(self.s.inputs['Roughness'],rough)
def georreferencia():
    m=Material('PNOA · terrenos y tejados de control',(.392,.331,.24))
    plano=m.atlas()
    pos=m.crear('NewGeometry','Calcarenita interpretada',-447,985)
    z=m.crear('SeparateXYZ','Normal vertical',-90,976,pos.outputs['Normal']).outputs[2]
    rocas=m.rango(.805,.341,z,'En los cortados',158,890)
    veta=m.crear('VectorMath','Variación por cota',-154,671,pos.outputs['Position'],(.344,.344,3.8))
    veta.operation='MULTIPLY'
    ruido=m.crear('TexNoise','Estratos',71,629)
    m.valor(ruido.inputs['Vector'],veta.outputs[0]);ruido.inputs['Scale'].default_value=1.36
    ruido.inputs['Detail'].default_value=4.5
    k=m.crear('ValToRGB','Gamones y caliza',319,632,ruido.outputs['Fac'])
    k.color_ramp.elements[0].position=.185;k.color_ramp.elements[0].color=(.093,.078,.061,1)
    k.color_ramp.elements[1].position=.788;k.color_ramp.elements[1].color=(.448,.371,.282,1)
    parcial=m.mezcla('MIX','Color de ladera',plano,.62,k.outputs[0],544,507)
    r=m.mezcla('MIX','Borde del escarpe',plano,rocas,parcial,737,372)
    m.valor(m.s.inputs['Base Color'],r)
    m.relieve(ruido.outputs['Fac'],rocas,.041)
    m.mat['procedencia']='Ortofotos IGN / SCNE. Con proyección vertical y material mixto interpretativo en las pendientes fuertes.'
    return m.mat
def paredes():
    mm=Material('Volumen pendiente · mortero provisional',(.556,.476,.384))
    uv=mm.crear('TexCoord','Proyección por cara',-744,310).outputs['UV']
    p=json.loads((aqui/'Texturas/Materiales.json').read_bytes())['muestras']['Revoco']
    def cargar(k,y):
        return mm.foto(aqui/'Texturas'/p[k]['archivo'],uv,-380,y,False).outputs[0]
    c,h=cargar('color',270),cargar('relieve',-68)
    tono=mm.crear('VertexColor','Tinte provisional',-346,583)
    tono.layer_name='Tinte'
    b=mm.mezcla('MULTIPLY','Modulación',tono.outputs[0],1.,c,43,275)
    mm.valor(mm.s.inputs['Base Color'],mm.escalar(b,1/p['media'],310,292))
    q=mm.crear('SeparateColor','Canales',55,-131,h)
    mm.relieve(q.outputs[0],.77,p['distancia'],q.outputs[1])
    mm.mat['estado']='A falta de documentación del frente. Escala métrica del patrón sin huecos supuestos ni huecos fotografiados.'
    return mm.mat
def hoja(follaje):
    nombre='Follaje'if follaje else 'Corteza'
    m=Material('Copa · '+nombre,(.12,.154,.061)if follaje else (.214,.166,.101))
    uv=m.crear('TexCoord','Plantilla métrica',-690,120).outputs['UV']
    p=m.foto(aqui/'Vegetacion'/(nombre+'.png'),uv,-411,151,follaje)
    a=m.crear('VertexColor','Luz del estrato',-412,403);a.layer_name='Tinte'
    b=m.mezcla('MULTIPLY','Tono de grupo',a.outputs[0],1.,p.outputs[0],32,145)
    m.valor(m.s.inputs['Base Color'],b)
    if follaje:
        mask=m.calc('GREATER_THAN',124,-128,p.outputs['Alpha'],.39)
        m.valor(m.s.inputs['Alpha'],mask)
        m.valor(m.s.inputs['Emission Color'],b)
        m.s.inputs['Emission Strength'].default_value=.144
    else:m.relieve(p.outputs[0],.45,.006)
    return m.mat

