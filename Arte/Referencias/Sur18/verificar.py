"""Contrasta la pieza candidata con el lote previo, sin activar variantes ni exportar fotogramas."""
from medir import *
from union import leer_lote,matriz
from collections import Counter
import argparse
def contar(c):return sum(c.values())
def comparar(anterior,nueva,metal=False):
    def puntos(rec,resto):
        pos=rec['caras']['POSITION']
        keys=map(bytes,matriz(rec))
        sel=[]
        for i,k in enumerate(keys):
            if resto[k]:
                sel.append(i)
                resto[k]-=1
        xyz=(pos[sel].reshape(-1,3)+rec['t'])[:,[0,2,1]]*[1,-1,1]
        return np.c_[uv(xyz),xyz[:,2]]
    def limites(v):
        return dict(minimo_uvz_m=res(v.min(axis=0)),maximo_uvz_m=res(v.max(axis=0)))
    a=leer_lote(anterior);b=leer_lote(nueva)
    assert set(a)==set(b)and len(a)==5
    iguales=0;retiros=[];altas=[];grupos={}
    for nombre in a:
        x=a[nombre];y=b[nombre]
        assert np.array_equal(x['t'],y['t'])
        viejos,nuevos=(Counter(map(bytes,matriz(w)))for w in (x,y))
        coinciden=contar(viejos&nuevos)
        menos=viejos-nuevos;mas=nuevos-viejos
        grupos[nombre]=dict(antes=x['n'],ahora=y['n'],identicos=coinciden,retirados=contar(menos),incorporados=contar(mas))
        iguales+=coinciden
        retiros.append(puntos(x,menos));altas.append(puntos(y,mas))
    bajas=np.concatenate(retiros);piezas=np.concatenate(altas)
    if metal:
        assert all(g['retirados']==g['incorporados']==0 for k,g in grupos.items()if k!='Metal')
        assert iguales==36276 and len(bajas)==3168 and len(piezas)==6336
        assert np.min(piezas[:,0])>=7.3924 and np.max(piezas[:,0])<=8.7512
        assert np.min(piezas[:,1])>=.0589 and np.max(piezas[:,1])<=.0851
        assert np.min(piezas[:,2])>=78.5129 and np.max(piezas[:,2])<=80.6727
    else:
        assert iguales==34260 and len(bajas)==36 and grupos['Piedra']['retirados']==12
        assert np.max(abs(bajas.min(axis=0)-[.011,-.008,77.118]))<.00002
        assert np.max(abs(bajas.max(axis=0)-[W-.013,.086,81.406]))<.00002
        assert -1e-5<=piezas[:,0].min()and piezas[:,0].max()<W
        assert np.max(piezas[:,1])<1.981
        vigas=piezas[piezas[:,1]>.08601]
        assert vigas[:,2].min()>81.03
        assert piezas[:,2].max()<81.41
    assert sha(nueva.parent/'mobiliario_sur18.json')==sha(anterior.parent/'mobiliario_sur18.json')
    for f,l in [(anterior,a),(nueva,b)]:
        meta=leer(f.with_suffix('.json'))
        assert meta['malla']['triangulos']==sum(g['n']for g in l.values())
        assert meta['malla']['primitivas']==len(l)
        assert meta['sustituye_visual']==[762]and meta['sobre_parte']==[761]
    return dict(control='Coincidencia binaria por triángulo con orientación, normales, color y UV. No se exige la misma posición en la tabla de caras.',
        suelo='Se comprueba aparte en Cotas.json. La malla de arquitectura no incluye la superficie de marcha.',
        sha256_base=sha(anterior),sha256_variante=sha(nueva),sha256_mobiliario_comun=sha(nueva.parent/'mobiliario_sur18.json'),
        identicos=iguales,salientes=len(bajas)//3,incorporados=len(piezas)//3,antes=iguales+len(bajas)//3,
        despues=iguales+len(piezas)//3,primitivas=len(a),grupos=grupos,retirado=limites(bajas),
        nuevo=limites(piezas),**({} if metal else dict(por_delante_del_muro=limites(vigas))))
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('variante',type=Path)
    args.add_argument('--base',type=Path,default=R)
    args.add_argument('--salida',type=Path)
    args.add_argument('--solo-tijeras',action='store_true')
    opt=args.parse_args()
    ret=comparar(opt.base/'Sur18_ensayo.glb',opt.variante/'Sur18_ensayo.glb',opt.solo_tijeras)
    guardar(opt.salida or D/('TijerasGLB.json'if opt.solo_tijeras else 'Geometria.json'),ret)
    print(ret['identicos'],ret['incorporados'],ret['despues'],ret.get('por_delante_del_muro',ret['nuevo']))
