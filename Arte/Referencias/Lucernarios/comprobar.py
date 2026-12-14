"""Verifica que los cinco paños se suman a 0551 sin quitar ni mover ninguna cara previa."""
import sys
sys.dont_write_bytecode=True
from nube import *
from geometria_control import triangulos
from collections import Counter
import hashlib,struct
def seguir(p):
    t,h=triangulos(p)
    b=p.read_bytes()
    d=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
    # Compara el multiconjunto de triángulos en coordenadas métricas, incluyendo repeticiones.
    f=Counter(row.tobytes()for row in np.ascontiguousarray(t.reshape(-1,9)))
    return f,dict(sha256_glb=h,bytes=len(b),triangulos=len(t),primitivas=sum(len(j['primitives'])for j in d['meshes']))
if __name__=='__main__':
    a,previo=seguir(base/'Anterior/Trigo.glb')
    b,extra=seguir(base/'Sobre0551.glb')
    c,actual=seguir(base.parent/'Trigo_ensayo.glb')
    igual=(base.parent/'mobiliario_trigo.json').read_bytes()==(base/'Anterior/mobiliario_trigo.json').read_bytes()
    old=leer(base/'Anterior/Trigo.json');new=leer(base.parent/'Trigo_ensayo.json')
    info=dict(anterior=previo,agregado=extra,actual=actual,caras_faltantes=(a+b-c).total(),
              caras_ajenas=(c-a-b).total(),perimetro_mobiliario_identico=igual,
              sustituye_visual=new['sustituye_visual'],colision_conservada=old['colision']==new['colision'])
    print(info)
    assert c==a+b and igual and old['sustituye_visual']==new['sustituye_visual']==[551]
    assert new['colision']==old['colision'] and actual['primitivas']==previo['primitivas']==7
    (base/'Integracion.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
