"""Contrasta juntas virtuales homólogas y relojes C3D de CMU. ezc3d 1.6.3."""
from cinematica import *
import ezc3d
from collections import defaultdict

juntas={'root':'PEL0','lowerback':'LBK0','upperback':'UBK0','thorax':'TRX0','head':'HED0'}
por_lado={'hipjoint':'HJ0','femur':'FE0','tibia':'TI0','foot':'FO0','clavicle':'CL0','humerus':'HU0','radius':'RA0'}
for lado in 'lr':
    juntas.update({lado+k:lado.upper()+v for k,v in por_lado.items()})

def medida(x):
    y=np.asarray(x)
    return dict(n=len(y),mediana_mm=round(float(np.median(y)),5),
                p95_mm=round(float(np.percentile(y,95)),5),max_mm=round(float(max(y)),5))

def comprobar(base):
    todo=defaultdict(list)
    r={}
    for k in SERIES:
        f=base/(k+'.c3d')
        c=ezc3d.c3d(str(f))
        datos=c['data']['points']
        n=datos.shape[2]
        hz=c['header']['points']['frame_rate']
        p=dict(np.load(base/(k+'.npz')))
        assert n==len(p['t']) and hz==p['hz']==c['parameters']['POINT']['RATE']['value'][0],k
        etiquetas=c['parameters']['POINT']['LABELS']['value']
        assert c['parameters']['POINT']['UNITS']['value'][0].strip().lower()=='mm'
        # Orden de captura (Z,X,Y) frente al archivo ASF con Y vertical.
        q={s.split(':')[-1]:l for s,l in zip(etiquetas,datos[[1,2,0]].transpose(1,2,0)/1000)}
        campos={}
        for j,i in juntas.items():
            if i not in q:continue
            errores=np.linalg.norm(q[i]-p[j],axis=1)*1000
            x=errores[np.isfinite(errores)]
            if len(x):
                campos[j]=medida(x)
                todo[j].extend(x)
        r[k]=dict(url=url(f.name),sha256=huella(f),cuadros=n,hz=int(hz),juntas=campos)
    resumen={j:medida(v) for j,v in todo.items()}
    for k,v in resumen.items():print(k,*v.values())
    print('Tomas',len(r),'con juntas',sum(bool(a['juntas']) for a in r.values()),'cuadros',sum(a['cuadros'] for a in r.values()))
    return dict(metodo='Coincidencia interna de dos exportaciones del mismo registro Vicon. Las juntas de eje calculadas no son medidas independientes del cuerpo real. Los pies distales pueden diferir por el modelo de articulación.',juntas=juntas,resumen=resumen,tomas=r)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('destino',type=Path)
    a.add_argument('--guardar',action='store_true')
    a.add_argument('--enlaces',action='store_true')
    args=a.parse_args()
    if args.enlaces:
        for k in SERIES:print(url(k+'.c3d'))
    else:
        resultado=comprobar(args.destino)
        f=Path(__file__).with_name('Cotejo_CMU.json')
        if args.guardar:f.write_text(json.dumps(resultado,ensure_ascii=False,indent=1)+'\n')
        else:assert resultado==json.loads(f.read_text())
