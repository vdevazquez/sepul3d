"""Muestreo independiente del filtrado y las tangentes de la piedra.

La prueba lee dos canales de la normal sin cuantizar bloques BC5. La separación
entre centros de muestra es de 3/768 m en la mampostería y (88/3)/2048 m en el talud.
"""
from pathlib import Path
import math
import struct
import json
from png8 import leer,sha

aqui=Path(__file__).resolve().parent
fuentes=aqui.parents[1]/'Arte/Luz/Caliza'

def medir(nombre):
    meta=json.loads((aqui/(nombre+'.json')).read_text(encoding='utf-8'))
    origen=meta['origen']
    muro=nombre=='Muro'
    if muro:
        n,h=origen['tamano_px']
        m,r=meta['tamano_UE']
        carpeta=aqui.parents[1]/'Arte/Geometria/Barbacana/Muro'
        color=leer((carpeta/'Color.png').read_bytes(),(n,h))
        altura=leer((carpeta/'Altura.png').read_bytes(),(n,h),1)
        paso=origen['ancho_m']/n
        assert paso==origen['fondo_m']/h and n/m==h/r
        for k,bloque in [('Color',color),('Altura',altura)]:
            canales=3 if k=='Color' else 1
            rgba=bytearray(b'\xff'*(4*n*h))
            for c in range(3):
                rgba[c::4]=b''.join(bloque[((j*n)*canales+c):((j+1)*n)*canales:canales] if canales==3 else
                                    bloque[j*n:(j+1)*n] for j in reversed(range(h)))
            assert sha(rgba)==origen['sin_compresion_RGBA8_desde_abajo'][k]
    else:
        n=h=origen['n']
        m=r=meta['lado_UE']
        color=leer((fuentes/(nombre+'_Color.png')).read_bytes(),n)
        altura=leer((fuentes/(nombre+'_Altura.png')).read_bytes(),n)[::3]
        paso=origen['periodo_m']/n
    cliente=leer((aqui/('T_'+nombre+'.png')).read_bytes(),(m,r))
    normal=leer((aqui/('T_'+nombre+'_N.png')).read_bytes(),(m,r))
    assert sha(cliente)==meta['rgb8_color_sha256'] and sha(normal)==meta['rgb8_normal_sha256']
    relieve=origen['relieve_m']/255.
    escala=origen.get('multiplicador',1.)
    def eje(i,total):
        return i%total
    def muestra(i,j):
        return eje(j,h)*n+eje(i,n)
    def apoyo(i,j):
        x=(i+.5)*n/m-.5
        y=(j+.5)*n/m-.5
        a,b=math.floor(x),math.floor(y)
        return [(eje(a+u,n),eje(b+v,h),(1-abs(x-a-u))*(1-abs(y-b-v))) for u in (0,1) for v in (0,1)]
    angulo=0.
    error=0.
    total=0
    for j in range(r):
        columnas=range(m) if j==0 or j+1==r else [0,m-1,*range(1,m-1,31)]
        for i in columnas:
            pesos=apoyo(i,j)
            k=3*(j*m+i)
            for canal in range(3):
                base=sum(color[muestra(x,y)*3+canal]*p for x,y,p in pesos)
                error=max(error,abs(base-cliente[k+canal])*escala/255.)
            def z(u,v):
                return relieve*sum(altura[muestra(x+u,y+v)]*p for x,y,p in pesos)
            dx=(z(1,0)-z(-1,0))/(2*paso)
            dy=(z(0,1)-z(0,-1))/(2*paso)
            u=normal[k]/127.5-1.
            v=normal[k+1]/127.5-1.
            assert u*u+v*v<=1.
            w=math.sqrt(1.-u*u-v*v)
            coseno=(w-u*dx-v*dy)/math.hypot(1.,dx,dy)
            angulo=max(angulo,math.degrees(math.acos(min(1.,coseno))))
            total+=1
    assert error<=escala/510.+1.e-14
    assert angulo<=(2. if nombre=='Caliza' else 1. if muro else .5)
    return total,angulo,error

def comprobar_primitivas():
    """Contrasta las dos familias de piedra con cada sección VIS1 ya embalada."""
    datos=aqui.parents[1]/'Content/Datos'
    fuentes_glb=json.loads((datos/'Ensayos.json').read_text(encoding='utf-8'))['fuentes']
    destinos={'Mampostería':1,'Mampostería clara':5}
    recuento={1:0,5:0,12:0,16:0,17:0}
    vertices={1:0,5:0,12:0,16:0,17:0}
    claros=set()
    with (datos/'Ensayos.spl').open('rb') as f:
        marca,total=struct.unpack('<4sI',f.read(8))
        assert marca==b'VIS1'
        for fuente in fuentes_glb:
            for material in fuente['materiales']:
                parte,n,c,tono,_,_=struct.unpack('<4I2f',f.read(24))
                assert parte==fuente['parte']
                familia=material.split(' · ')[0]
                clave={'Sillería · Regidor':16,'Mampostería · Castillo':17}.get(material,destinos.get(familia))
                if clave==1 and Path(fuente['archivo']).stem in ('Remate_ensayo','Merlones_ensayo'):clave=12
                total-=1
                if not clave:
                    assert (tono>>24) not in recuento
                    f.seek(36*n+12*c,1)
                    continue
                assert (tono>>24)==clave
                recuento[clave]+=1
                vertices[clave]+=n
                if clave==5:claros.add(Path(fuente['archivo']).stem)
                raw=(aqui.parents[1]/fuente['archivo']).read_bytes()
                assert sha(raw)==fuente['sha256']
                largo=struct.unpack_from('<I',raw,12)[0]
                glb=json.loads(raw[20:20+largo])
                indice=next(i for i,m in enumerate(glb['materials']) if m['name']==material)
                objetos=[p for m in glb['meshes'] for p in m['primitives'] if p['material']==indice]
                assert len(objetos)==1
                a=glb['accessors'][objetos[0]['attributes']['TEXCOORD_0']]
                b=glb['bufferViews'][a['bufferView']]
                assert a['count']==n and a['componentType']==5126 and a['type']=='VEC2'
                inicio=28+largo+b.get('byteOffset',0)+a.get('byteOffset',0)
                paso=b.get('byteStride',8)
                for i,uv in enumerate(struct.iter_unpack('<24x2f4x',f.read(36*n))):
                    assert uv==struct.unpack_from('<2f',raw,inicio+i*paso)
                f.seek(12*c,1)
        assert not total and not f.read(1)
    assert {'Carcel_ensayo','Castillo_ensayo','Encuentro_ensayo'}<=claros
    assert recuento[12]==2 and recuento[16]==recuento[17]==1
    print(f"147 OK  Coordenadas idénticas a glTF en la sillería del Regidor y los torreones · {vertices[16]} y {vertices[17]} vértices.")
    print(f"79 OK  UV de glTF a VIS1 sin cambios. Junta profunda en {recuento[1]} secciones y {vertices[1]} vértices. "
          f"Enrasada en {recuento[5]} secciones y {vertices[5]} vértices. Muro continuo en {vertices[12]} vértices del remate y los merlones.")

if __name__=='__main__':
    comprobar_primitivas()
    a,b,c=medir('Caliza')
    d,e,f=medir('Enrasada')
    print(f'76 OK  Mampostería · {a+d} normales antes de comprimir. Máximos de {b:.4f}° en la profunda '
          f'y {e:.4f}° en la enrasada. Error máximo de color lineal {max(c,f):.6f}.')
    g,i,j=medir('Muro')
    print(f'88 OK  Barbacana · {g} muestras con repetición. Error angular {i:.4f}° y de color {j:.6f}. '
          'Se verificaron ambos mapas RGBA y su orientación de lectura.')
