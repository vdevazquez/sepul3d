"""Sensibilidad de los ajustes. No se usan los ecos laterales de la escalera."""
from ensayar import *
import os
def seleccionar(lado,modo,**kwargs):
    a=Ajuste(lado,**kwargs).calcular()
    return (poniente if lado=='O'else levante)(a)
def guardar(res,destino):
    Path(destino).write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n')
def pruebas(destino):
    o=Ajuste('O').calcular();e=Ajuste('E').calcular()
    res={'O':{},'E':{}}
    res['O']['separadas']=poniente(o)
    res['E']['separadas']=levante(e)
    n=conjuntos(o,e)
    res['O']['comun']=poniente(o)
    res['E']['comun']=levante(e)
    print('común',n,flush=True)
    for lado in ['O','E']:
        a={'focal_EXIF':dict(fixf=True),'focal_corta':dict(fixf=True,focal=.97),
        'focal_larga':dict(fixf=True,focal=1.03),'punto_principal_A':dict(centro=(6.,-6.)),
        'punto_principal_B':dict(centro=(-6.,6.)),'sin_correspondencia':dict(con_apoyo=False)}
        if lado=='O':
            a.update({'sin_suelo':dict(apoyar=False),'muro_CP':dict(muro=0.),
                      'muro_interior':dict(muro=-.32),'sin_torre':dict(excluir=['N torre','S torre']),
                      'sin_galeria':dict(excluir=['N teja galería','S teja galería']),
                      'sin_esquina':dict(excluir=['N muro galería'])})
        else:
            a.update({'sin_esquina':dict(excluir=['S esquina galería']),
                     'sin_2010':dict(nums=[25,28,41]),'sin_2017':dict(nums=[25,28,4]),
                     'solo_2012':dict(nums=[25,28]),'sin_cornisa':dict(excluir=['S cornisa lateral']),
                     'sin_hombro':dict(excluir=['S hombro nave'])})
        for caso,op in a.items():
            r=seleccionar(lado,caso,**op)
            res[lado][caso]=r
            print(lado,caso,r.get('centro'),r.get('altura'),flush=True)
            guardar(res,destino)
    return res
if __name__=='__main__':
    pruebas(sys.argv[1])
