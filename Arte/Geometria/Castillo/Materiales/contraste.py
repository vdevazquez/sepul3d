"""Contrasta el modelo redistribuible sin depender de las estructuras de Blender."""
from pathlib import Path
from collections import Counter
import os,json,sys,hashlib,struct
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.getenv('FABRICA',D)).resolve()
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from leer_glb import primitivas
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def guardar(p,o):Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def canonico(f):
    a,b,c=(v.tobytes()for v in f)
    return min(a+b+c,b+c+a,c+a+b)
def trias(malla,limitado=6):
    p,n,c,u,f=malla
    q=np.c_[p,n,c,u].astype('<f4')
    assert np.isfinite(q).all()
    q[q==0]=0
    return Counter(canonico(t)for t in q[:,:limitado][f])
def residuos(w):
    return float(np.abs(w).max())
def comparar():
    original=D.parent/'Portal1/Casa_del_Regidor.glb'
    activo=salida/'Fabrica.glb'
    d=leer(activo.with_suffix('.json'))
    assert sha(original)==d['portal']
    for k in ('blend','glb'):assert sha(activo.with_suffix('.'+k))==d['sha256_'+k]
    for k,h in d['sha256_fuentes'].items():assert sha(D/k)==h,k
    bina=activo.read_bytes()
    modelo=json.loads(bina[20:20+struct.unpack_from('<I',bina,12)[0]])
    assert not modelo.get('images')and not modelo.get('textures')
    colores={mat['name']:mat['pbrMetallicRoughness'].get('baseColorFactor',[1]*4) for mat in modelo['materials']}
    assert all(v==[1,1,1,1]for v in colores.values())
    A={k.split(' · ')[0]:q for k,*q in primitivas(original)}
    B={k.split(' · ')[0]:q for k,*q in primitivas(activo)}
    assert len(A)==9 and len(B)==10 and set(A)|{'Sillería'}==set(B)
    comp={'portal':sha(original),'fabrica':sha(activo),
          'metodo':'Igualdad por triángulos orientados con posición y normal en E,N,H. En los materiales ajenos a la prueba se verifican también color y UV. Se analizan por separado todas las esquinas de textura del frente del 1 y el desarrollo de los torreones.',
          'triangulos':{},'desarrollo':{}}
    for k,m in A.items():
        limit=6 if k in ('Piedra','Mampostería')else 11
        x,y=trias(m,limit),trias(B[k],limit)
        detalle={'antes':x.total(),'ahora':y.total(),'componentes_comprobadas':limit}
        if k=='Piedra':
            movidas=trias(B['Sillería'])
            detalle['en_silleria']=movidas.total()
            assert movidas.total()==(d['bloques_0540']+sum(d['molduras'].values()))*12 and not (trias(B[k],11)-trias(m,11))
            y.update(movidas)
        detalle.update(altas=(y-x).total(),bajas=(x-y).total())
        assert x==y,(k,detalle)
        comp['triangulos'][k]=detalle
    comp['total']=sum(t['antes']for t in comp['triangulos'].values())
    assert comp['total']==62368==d['malla']['triangulos']
    for k,m in d['mapas'].items():
        assert m['nombre'] in colores
        carpeta=salida/m['directorio']
        assert sha(carpeta/'Mapas.json')==m['sha256_ficha']
        datos=leer(carpeta/'Mapas.json')
        assert datos['nombre']==m['nombre']
        for f,h in datos['entradas'].items():assert sha(D/f)==h
        for f,h in datos['sha256'].items():
            assert sha(carpeta/f)==h
            with Image.open(carpeta/f)as img:
                assert list(img.size)==datos['tamano_px']and img.mode==('L'if f=='Altura.png'else 'RGB')
                img.verify()
        rgb=np.array(list(bytes.fromhex(datos['coeficiente_color_sRGB'])))/255
        rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        p,n,c,u,idx=B[k]
        error=residuos(c-rgb)
        assert error<1.e-7
        out={'nombre':m['nombre'],'sha256_ficha':m['sha256_ficha'],'error_color_lineal':error,
             'muestras_uv':len(u),'uv_min':u.min(0).tolist(),'uv_max':u.max(0).tolist()}
        if k=='Mampostería':
            a,b,_,v,caras=A[k]
            assert np.array_equal(a,p) and np.array_equal(b,n) and np.array_equal(caras,idx)
            out['error_uv_max_px']=residuos((u-v/4)*datos['tamano_px'])
            assert out['error_uv_max_px']<.0005
        else:
            assert u.min()>=0 and u.max()<=1
            q=u[idx]
            areas=abs(np.linalg.det(q[:,1:,:]-q[:,:1,:]))*.5
            out['area_minima_en_texeles']=float(areas.min()*np.prod(datos['tamano_px']))
            assert areas.min()>1.e-12
            t=np.array([3.34,9.36])/np.hypot(3.34,9.36)
            nplano=t[::-1]*[1,-1]
            dorso=(p[:,:2]-[47.35,-20.64])@nplano
            exterior=n[:,:2]@nplano>.9999
            frente=exterior&(dorso<=.00901)
            otras=exterior&~frente
            out['triangulos_exteriores_molduras']=int(otras[idx].all(1).sum())
            assert out['triangulos_exteriores_molduras']==2*sum(d['molduras'].values())
            assert u[otras,1].min()>=1-1.611/datos['fondo_m']
            cubiertas=otras[idx].all(1)
            caras=p[idx[cubiertas]]
            m=np.linalg.norm(caras[:,1:,:]-caras[:,:1,:],axis=2)
            origen=q[cubiertas]
            grafico=(origen[:,1:,:]-origen[:,:1,:])*[datos['ancho_m'],datos['fondo_m']]
            ratio=np.linalg.norm(grafico,axis=2)/m
            out['escala_lineal_molduras']=np.percentile(ratio,[0,50,100]).round(6).tolist()
            assert np.min(ratio)>.988 and np.max(ratio)<1.001
            assert np.all(frente[idx].all(1)==frente[idx].any(1))
            s=(p[:,:2]-[47.35,-20.64])@t
            z=p[:,2]
            uv=np.c_[s/datos['ancho_m'],1-(z-datos['cota_inferior_m'])/datos['fondo_m']]
            out['error_uv_max_px']=residuos((u-uv)[frente]*datos['tamano_px'])
            out['triangulos_exteriores']=int(frente[idx].all(1).sum())
            out['superficie_bruta_exterior_m2']=float(areas[frente[idx].all(1)].sum()*datos['ancho_m']*datos['fondo_m'])
            assert out['triangulos_exteriores']==d['bloques_0540']*2
            assert out['error_uv_max_px']<.002
        comp['desarrollo'][k]=out
    guardar(salida/'Contraste.json',comp)
    for k,v in comp['desarrollo'].items():print(k,v)
    print(comp['total'],'triángulos comprobados.')
if __name__=='__main__':comparar()
