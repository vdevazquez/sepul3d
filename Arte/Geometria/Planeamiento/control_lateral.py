"""Verifica en los GLB del estudio el contacto de la bajante, los huecos y las superficies.
Se trabaja en m. Solo NumPy y SciPy, sin leer imágenes externas ni modificar el montaje.
"""
from pathlib import Path
from collections import Counter
import math,sys,hashlib,json
import numpy as np
from scipy.spatial.transform import Rotation
out=Path(__file__).parent.resolve()
geom=out.parent
sys.path.insert(0,str(geom/'Castillo'))
sys.path.insert(0,str(geom.parent/'Referencias'))
from perfil import glb
from geometria_control import corte_vertical
from frente29 import leer,A,T,N,w
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def guardar(p,a):p.write_text(json.dumps(a,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def leer_malla(path):
    materiales={}
    for name,p,f,uv in glb(path):
        k=name.split(' · ')[0]
        tri=p[f]
        assert np.isfinite(uv).all() and np.isfinite(tri).all()
        assert np.min(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=-1))>1.e-9
        materiales[k]=tri
    return materiales
def primer_contacto(grupos,xy):
    K=list(grupos)
    order=[]
    for k in K:order.append(corte_vertical(grupos[k],xy))
    Z=np.vstack(order);indices=np.argmax(Z,axis=0)
    return np.array(K)[indices],np.max(Z,axis=0)
def control31():
    ctrl=leer(geom/'control_carcel.json')
    pt=np.array(ctrl['control_xy_por_indice'])
    esquina=pt[3]
    frente=pt[4]-pt[3];frente/=np.linalg.norm(frente)
    fondo=frente[::-1]*[1,-1]
    chaflan=pt[3]-pt[2];chaflan/=np.linalg.norm(chaflan)
    derecho=chaflan[::-1]*[1,-1]
    # El eje del tubo no cambia. Solo cambia el saliente de once dovelas y del remate.
    centro=esquina+frente*.028+fondo*.152
    dist=float((centro-esquina)@derecho)
    muestras=np.linspace(80.63,82.04,283)
    puntos=np.c_[np.tile(centro,(len(muestras),1)),muestras]
    def pose(p):
        x,y,z,az,el,bank=p
        rot=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
        def screen(q):
            a,b,c=np.moveaxis((q-[x,y,z])@rot,-1,0)
            assert np.min(b)>0
            return np.stack((a/b,c/b,1/b),axis=-1)
        return screen
    # Toma de la antigua cárcel de Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0.
    # Se utiliza la segunda de las cámaras ya ajustadas en el control de la cárcel.
    pr=pose(ctrl['variantes'][1]['pose'])
    def test(name):
        path=out/(name+'.glb')
        groups=leer_malla(path)
        # Cámara perpendicular a la arista del chaflán, ortográfica de control.
        def cara(q):
            xy=q[...,:2]-esquina
            return np.stack((xy@chaflan,q[...,2],xy@derecho),axis=-1)
        report={'sha256':sha(path)}
        for proj,key in [(cara,'chaflan'),(pr,'vista_2016')]:
            q={k:proj(t) for k,t in groups.items()}
            pixels=proj(puntos)[:,:2]
            materiales,z=primer_contacto(q,pixels)
            assert np.isfinite(z).all()
            clip=muestras[materiales!='Metal']
            report[key]=dict(muestras=len(z),materiales=dict(Counter(materiales.tolist())),
                 intervalo_ciego_m=[round(float(t),4)for t in [clip.min(),clip.max()]]if len(clip)else [])
        return report
    ant=test('Carcel31C');nuevo=test('Carcel31D')
    variantes={k:test('Carcel31'+k) for k in ('E','F')}
    for r in variantes.values():
        assert all(not r[k]['intervalo_ciego_m'] for k in ('chaflan','vista_2016'))
    assert ant['chaflan']['intervalo_ciego_m']
    assert not nuevo['chaflan']['intervalo_ciego_m'] and not nuevo['vista_2016']['intervalo_ciego_m']
    data={'aristas':['F0542-00-031','F0542-00-032'],'abscisa_bajante_m':.028,'radio_bajante_m':.053,'centro_xy_m':centro.round(5).tolist(),
        'relieve_eje_desde_32_m':round(dist,5),'relieve_max_moldura_m':.067,
        'margen_al_cilindro_m':round(dist-.067-.053,5),'muestras_paso_m':.005,'antes':ant,'propuesta':nuevo,'variantes':variantes,
        'aviso':'Se verifica continuidad de metal sobre el eje aparente del tubo, sin cambiar su planta. El relieve propuesto ajusta el contacto de dos caras en la maqueta. No es una medida del relieve real.'}
    guardar(out/'Alero31.json',data)
    return data

def control29(opcion='D'):
    informe=leer(out/('Castillo29'+opcion+'.json'))
    fr=informe['frente_29']
    r=leer(out/'Frente29.json')
    assert sha(out/'Frente29.json')==fr['ajuste_sha256']
    def proyectar(q):
        xy=q[...,:2]-A
        return np.stack([xy@T,q[...,2],xy@N],axis=-1)
    def material(mallas,puntos):
        tipos,prof=primer_contacto(mallas,np.array(puntos))
        assert np.isfinite(prof).all() and (prof>.03).all()
        return dict(materiales=dict(Counter(tipos.tolist())),profundidad_media_m=round(float(prof.mean()),5),
                    profundidad_max_m=round(float(prof.max()),5))
    def malla(path):
        malla=leer_malla(path)
        corte={}
        for k,r in malla.items():
            projected=proyectar(r)
            keep=(projected[:,:,2].min(axis=1)<=.60)&(projected[:,:,2].max(axis=1)>-.2)
            if np.any(keep):corte[k]=projected[keep]
        return malla,corte
    path=out/('Castillo29'+opcion+'.glb')
    grupos,ensayo=malla(path)
    antes,previo=malla(out/'Castillo29C.glb')
    controles={}
    for i,registro in enumerate(fr['ventanas']+fr['paños_inferiores']):
        x,X,z,Z=registro.get('hueco_u0_u1_z0_z1_m',registro.get('intervalo_m'))
        xx,zz=np.meshgrid(np.linspace(x+.09,X-.09,17),np.linspace(z+.07,Z-.07,15))
        puntos=np.stack((xx.flatten(),zz.flatten()),axis=-1)
        controles[str(i+1)]=material(ensayo,puntos)
        if i!=7:assert controles[str(i+1)]['materiales'].get('Cristal',0)>100
    # Se identifica cualquier diferencia de posición por comparación de caras,
    # sin suponer el mismo orden de primitivas en las dos exportaciones.
    def conjunto(grupos):
        salida=Counter()
        for k,tri in grupos.items():
            for v in tri:
                m=(k,tuple(sorted(map(tuple,v))))
                salida[m]+=1
        return salida
    origen=conjunto(antes);nuevo=conjunto(grupos)
    comunes=sum((origen & nuevo).values())
    a=proyectar(np.array([v for _,v in (origen-nuevo).elements()]))
    b=proyectar(np.array([v for _,v in (nuevo-origen).elements()]))
    assert len(a)+comunes==sum(len(v)for v in antes.values())
    assert len(b)+comunes==sum(len(v)for v in grupos.values())
    assert len(b)>100 and comunes>48000
    def rangos(x):
        return np.round([np.min(x,axis=(0,1)),np.max(x,axis=(0,1))],5).tolist()
    assert a[:,:,0].min()>-.01 and a[:,:,0].max()<w+.01 and a[:,:,1].max()<87.951
    assert b[:,:,0].min()>-.60 and b[:,:,0].max()<w+.01 and b[:,:,1].max()<87.951
    assert b[:,:,2].max()<.46
    # Verificación de cara continua a distancia de la esquina de 0540.
    u,z=np.meshgrid(np.linspace(.10,w-.25,170),np.linspace(78.40,87.6,146))
    contacto=material(ensayo,np.c_[u.ravel(),z.ravel()])
    report={'sha256_variante':sha(path),'sha256_anterior':sha(out/'Castillo29C.glb'),
            'caras_comunes_en_material_y_geometria':comunes,'retiradas':len(a),'nuevas':len(b),
            'en_U_Z_saliente_anterior_m':rangos(a),'en_U_Z_saliente_nuevo_m':rangos(b),
            'encuentros_en_los_huecos':controles,'muestras_continuidad':u.size,'continuidad':contacto,
            'protocolo':'Vista ortográfica normal al paño F0542/29. Control de un área interior de cada hueco y de la superficie frontal. No acredita profundidad ni material real. El intervalo U puede incluir la prolongación de los dos cables hacia la bajante contigua.'}
    guardar(out/('Verificacion_29.json' if opcion=='D' else 'Verificacion_29'+opcion+'.json'),report)
    return report
if __name__=='__main__':
    print(control31())
    print(control29())
    print(control29('F'))
