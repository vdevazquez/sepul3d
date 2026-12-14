"""Visibilidad bajo canalones y contraste de la escala del desarrollo de piedra."""
from pathlib import Path
import math,sys,struct,json,hashlib
import numpy as np
sys.dont_write_bytecode=True
from faldones import L,P,triangulos,aqui,rango,corte_vertical,leer
from control import anterior
def rutas(codigo):
    if codigo=='A':return [anterior(n)for n in ['Encuentro','Carcel','Castillo']]
    return [aqui/('Esquina_clara.glb'if codigo in 'FG'else('Esquina_cubierta.glb'if codigo=='C'else'Esquina_caliza.glb')),
            P/('Carcel31'+('F'if codigo=='G'else codigo)+'.glb'),P/('Castillo29'+('D'if codigo=='E'else codigo)+'.glb')]
def secciones(codigo):
    arr=[];hashes={}
    for r in rutas(codigo):
        t,h=triangulos(r)
        hashes[r.name]=h
        arr.append(t)
    todos=np.concatenate(arr)
    g=todos[(todos[:,:,2].max(axis=1)>=86.20)&(todos[:,:,2].min(axis=1)<88.9)]
    datos=[]
    for i,(o,t,n,l,v,h,m) in enumerate(L):
        s=g[:,:,:2]-o
        f=np.stack([s@t,g[:,:,2],s@n],axis=-1)
        valid=(f[:,:,0].min(axis=1)<l+.12)&(f[:,:,0].max(axis=1)>-.12)&(f[:,:,2].max(axis=1)>-.36)&(f[:,:,2].min(axis=1)<.39)
        val=f[valid]
        for ang in [0.,25.,48.]:
            B=val.copy();m0=math.tan(math.radians(ang));B[:,:,1]+=B[:,:,2]*m0
            uu,zz=np.meshgrid(np.linspace(.035,l-.035,round(l/.04)),np.arange(0.,-.73-v*m0,-.01))
            u=uu.ravel();z=(zz-.028+h+(m-h)*uu/l+m0*v).ravel()
            d=corte_vertical(B,np.c_[u,z])
            mal=(d<-.21)|(d>.46)
            fila=dict(arista=f'F0542-00-{33-i:03d}',elevacion_grados=ang,n=len(d),fuera_intervalo=int(mal.sum()))
            if mal.any():
                fila['u_fuera_intervalo_m']=rango(u[mal])
                fila['z_proyectada_en_fachada_fuera_intervalo_m']=rango(z[mal])
            datos.append(fila)
    return dict(sha256=hashes,rayos=sum(i['n']for i in datos),fuera_intervalo=sum(i['fuera_intervalo']for i in datos),bandas=datos)
def revisar_uv(path):
    # Verificación de la primitiva final y de su capa de coordenadas. El primer
    # y el segundo componente de UV deben tener la escala de las caras reales.
    bb=path.read_bytes()
    l=struct.unpack_from('<I',bb,12)[0]
    doc=json.loads(bb[20:20+l])
    assert not doc.get('images')and not doc.get('textures')
    def data(i):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        assert 'byteStride'not in b
        return np.frombuffer(bb,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=n*a['count'],
             offset=28+l+a.get('byteOffset',0)+b.get('byteOffset',0)).reshape((-1,n))
    muestras=[]
    for m in doc['meshes']:
        for p in m['primitives']:
            nombre=doc['materials'][p['material']]['name']
            if not nombre.startswith(('Mampostería · ','Mampostería clara · ')):continue
            i=data(p['indices']).reshape((-1,3));v=data(p['attributes']['POSITION'])[i].astype(float)
            uv=data(p['attributes']['TEXCOORD_0'])[i].astype(float)
            assert np.isfinite(uv).all()
            distancia=lambda q:np.linalg.norm(q-np.roll(q,1,axis=1),axis=2)
            dif=abs(distancia(v)-distancia(uv))
            assert dif.max()<.00002
            muestras.append(dict(material=nombre,triangulos=len(i),lados=dif.size,error_lado_maximo_m=round(float(dif.max()),9),
                                uv_min=np.min(uv,axis=(0,1)).round(5).tolist(),uv_max=np.max(uv,axis=(0,1)).round(5).tolist()))
    assert len(muestras)==1
    return dict(sha256=hashlib.sha256(bb).hexdigest(),verificaciones=muestras)
if __name__=='__main__':
    d=dict(convencion='Cinco paños en las coordenadas del Catastro. Rayos paralelos normales al paño, ligeramente por debajo de la cota elegida del canalón. La diferencia se proyecta en el plano catastral. Muestreo horizontal cercano a 4 cm, vertical de 1 cm. Se retiran 35 mm de cada esquina. Se comprueba el acabado visual, sin la masa original.',
           limites='Vuelos admisibles entre −21 y +46 cm. Todas las variantes se miden contra el mismo perfil de 2025, interpolado entre los retornos. Un fallo en A puede deberse a que su cornisa queda por debajo de la altura propuesta. Esta prueba no determina si se ve el cielo ni verifica impermeabilidad.',
           UV=revisar_uv(aqui/'Esquina_caliza.glb'))
    codigos='ACDE'
    if all(p.is_file() for p in rutas('F')):
        d['UV_clara']=revisar_uv(aqui/'Esquina_clara.glb')
        # Comprobar la igualdad byte a byte de coordenadas, normales, color y UV.
        def carga(r):
            g=r.read_bytes();return g[28+struct.unpack_from('<I',g,12)[0]:]
        assert carga(aqui/'Esquina_caliza.glb')==carga(aqui/'Esquina_clara.glb')
        d['binario_identico_D_F']=hashlib.sha256(carga(aqui/'Esquina_clara.glb')).hexdigest()
        codigos+='F'
        if all(r.is_file() for r in rutas('G')):codigos+='G'
    for cod in codigos:
        r=d[cod]=secciones(cod)
        print(cod,r['rayos'],r['fuera_intervalo'])
    assert all(d[k]['fuera_intervalo']==0 for k in codigos if k!='A')
    (aqui/'Uniones.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
