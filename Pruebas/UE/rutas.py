"""Contraste numérico del terreno en el archivo SPL1 que lee el módulo UE.
No utiliza Unreal. No certifica colisiones en el motor ni medidas sobre el terreno.
"""
from pathlib import Path
import math
import json
import struct
import sys
import statistics
sys.dont_write_bytecode=True
from capas import ajustes

root=Path(__file__).resolve().parents[2]
datos=root/'Content'/'Datos'
def leer(p): return json.loads(p.read_text(encoding="utf-8"))
malla=(datos/'Maqueta.spl').read_bytes()
assert struct.unpack_from('<iII',malla,12)==(-1,90000,178802)
dem=leer(root/'BaseOriginal'/'Base_Sepulveda'/'MDT05.json')
nube=leer(root/'Arte'/'Nube'/'suelo2025.json')
nube_spl=(datos/'Suelo2025.spl').read_bytes()
assert struct.unpack_from('<4sI',nube_spl)==(b'LDR1',611)
assert len(nube_spl)==8+611*611*4
rutas=dict(leer(datos/'EjesOSM.json'))
prueba=[rutas[k] for k in ('292739224','32451203','32451172')]+[rutas['31729919'][:6]]
assert all(a[-1]==b[0] for a,b in zip(prueba,prueba[1:]))
puerta=leer(datos/'PasoAzogue.json')
maniobra=prueba[0]+sum([v[1:] for v in prueba[1:-1]],[])+prueba[-1][1:2]+puerta['umbrales']+prueba[-1][3:]

def punto(i): return struct.unpack_from('<fff',malla,24+i*12)
def terreno(x,y):
    f=(747.5-y)/5
    c=(x+747.5)/5
    i,j=int(f),int(c)
    base=i*300+j
    indices=struct.unpack_from('<6I',malla,24+90000*12+(i*299+j)*24)
    assert set(indices)=={base,base+1,base+300,base+301}
    for l in (0,3):
        a,b,d=[punto(k) for k in indices[l:l+3]]
        def det(p,q,r):
            return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
        t=det(a,b,d)
        u=det(a,(x,y),d)/t
        v=det(a,b,(x,y))/t
        if min(u,v,1-u-v)>=-1e-8:
            return a[2]+u*(b[2]-a[2])+v*(d[2]-a[2])
    raise ValueError([x,y])
def bilineal(x,y):
    f=(747.5-y)/5
    c=(x+747.5)/5
    i,j=int(f),int(c)
    a,b=f-i,c-j
    return ((1-a)*((1-b)*dem[i][j]+b*dem[i][j+1])+a*((1-b)*dem[i+1][j]+b*dem[i+1][j+1]))-900
def triangulos(vertices,caras):
    return [(vertices[i],vertices[j],vertices[k]) for i,j,k,m in caras]

def ajustes_json():
    nodos={}
    for ruta in ajustes(root/'Arte'):
        p=leer(ruta)
        caras=triangulos(p['vertices'],p['triangulos'])
        for c in p['celdas']: nodos[tuple(c)]=caras
    return nodos

def ajustes_spl():
    b=(datos/'Borde.spl').read_bytes()
    sig,n,nv,nt=struct.unpack_from('<4sIII',b)
    assert sig==b'BOR1' and len(b)==16+8*n+12*nv+16*nt
    puntos=list(struct.iter_unpack('<fff',b[16+8*n:16+8*n+12*nv]))
    caras=triangulos(puntos,struct.iter_unpack('<4I',b[16+8*n+12*nv:]))
    return {c:caras for c in struct.iter_unpack('<II',b[16:16+8*n])}

correccion=ajustes_json()
ensayo=ajustes_spl()
assert set(ensayo)==set(correccion)

def superficie(x,y,lector,parches):
    c=(x+152.5)*2
    f=(152.5-y)*2
    i,j=int(f),int(c)
    if (i,j) in parches:
        punto=(x,y)
        def det(a,b,c):
            return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        altura=None
        for a,b,d in parches[i,j]:
            area=det(a,b,d)
            if abs(area)<1e-10:continue
            u,v=det(a,punto,d)/area,det(a,b,punto)/area
            if min(u,v,1-u-v)<-1e-6:continue
            z=a[2]+u*(b[2]-a[2])+v*(d[2]-a[2])
            altura=z if altura is None else max(altura,z)
        if altura is None:raise ValueError((x,y,i,j))
        return altura
    u,v=c-j,f-i
    def m(fila,col):
        return lector(fila,col)
    if u+v<=1:
        return m(i,j)*(1-u-v)+m(i+1,j)*v+m(i,j+1)*u
    return m(i+1,j+1)*(u+v-1)+m(i+1,j)*(1-u)+m(i,j+1)*(1-v)
def perfil(pts):
    estaciones=[]
    longitud=0
    for a,b in zip(pts,pts[1:]):
        d=math.dist(a,b)
        n=math.ceil(d/.20)
        for k in range(n):
            x,y=[i+(j-i)*k/n for i,j in zip(a,b)]
            estaciones.append((longitud+d*k/n,x,y))
        longitud+=d
    estaciones.append((longitud,*pts[-1]))
    z=[terreno(x,y) for _,x,y in estaciones]
    t=[superficie(x,y,lambda i,j:nube[i][j],correccion) for _,x,y in estaciones]
    lab=[superficie(x,y,lambda i,j:struct.unpack_from('<f',nube_spl,8+4*(611*i+j))[0],ensayo) for _,x,y in estaciones]
    s=[bilineal(x,y) for _,x,y in estaciones]
    error=[abs(i-j) for i,j in zip(lab,t)]
    assert max(error)<1e-5
    peor=estaciones[error.index(max(error))]
    ajustadas=sum((int((152.5-y)*2),int((x+152.5)*2)) in correccion for _,x,y in estaciones)
    return dict(muestras=len(z),en_ajustes=ajustadas,planta_m=longitud,desnivel_referencia_m=z[-1]-z[0],
                desnivel_ensayo_m=lab[-1]-lab[0],
                desnivel_bilineal_m=s[-1]-s[0],desnivel_malla_json_m=t[-1]-t[0],
                error_medio_abs_m=statistics.mean(error),
                error_maximo_ldr_json_m=max(error),
                peor_estacion_m_XY_local=list(peor),
                pendientes_triangulares_maximas_pct=[
                    max(100*(b-a)/(q[0]-p[0]) for a,b,p,q in zip(lab,lab[1:],estaciones,estaciones[1:])),
                    min(100*(b-a)/(q[0]-p[0]) for a,b,p,q in zip(lab,lab[1:],estaciones,estaciones[1:]))])
def z_ldr(i,j):return struct.unpack_from('<f',nube_spl,8+(i*611+j)*4)[0]
borde=max(abs(z_ldr(i,j)-bilineal(j*.5-152.5,152.5-i*.5)) for i in range(611) for j in range(611) if i in (0,610) or j in (0,610))
assert borde<.006
informe={
 "desajuste_maximo_borde_m":borde,
 "metodo":"MDT05 de IGN triangulado por Blender y exportado SPL1 frente a la interpolación bilineal del mismo MDT, la malla central de 0,5 m de Arte/Nube y los archivos de ensayo LDR1 y BOR1. Se incluye el plano de cada triángulo de la envolvente de los ajustes. Sin ejecución de Unreal. Sin medición independiente de terreno.",
 "barbacana":perfil(prueba[2]),
 "trigo_azogue_museo":perfil(prueba[0]+sum([v[1:] for v in prueba[1:]],[])),
 "trigo_azogue_museo_por_umbrales":perfil(maniobra),
 "subida":perfil(rutas['292662915'][::-1]),
 "bajada":perfil(rutas['292662915'])}
print(f"Unión con el MDT05 · desajuste máximo de borde {borde:.8f} m.")
for k,d in list(informe.items())[2:]:
    print(f"{k}: {d['planta_m']:.3f} m en planta, desnivel {d['desnivel_ensayo_m']:+.3f} m, {d['en_ajustes']} muestras en correcciones, desfase vertical máximo frente al JSON ajustado {d['error_maximo_ldr_json_m']:.8f} m")
salida=json.dumps(informe,ensure_ascii=False,indent=2)
archivo=Path(__file__).with_name('rutas.json')
if '--comprobar' in sys.argv:
    if leer(archivo)!=informe: raise AssertionError("El perfil ha cambiado. Revisar rutas.py.")
else: archivo.write_text(salida,encoding='utf-8')
