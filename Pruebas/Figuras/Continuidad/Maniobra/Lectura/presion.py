"""Contrasta recorridos y situaciones forzadas. Los roces se conservan en bruto."""
from pathlib import Path
from argparse import ArgumentParser
import hashlib
import json

D = Path(__file__).resolve().parent
WEB = D.parents[4]/'PrototipoWeb'
CTRL = D.parent/'Presion/ramalD.js.txt'
PRUEBAS = D.parents[1]/'Hilo/Flanco'
ARCHIVOS = [WEB/f for f in ('continuidad.js','figuras.js','geo.js','motor.js','contactoMula.js','ramal.js')]
ARCHIVOS += [CTRL, D.parent/'inicio.mjs', D.parent/'presion.sh', PRUEBAS/'cordon.mjs', PRUEBAS/'Cordon/poses.mjs']
CAMPOS = ('cuadros','atada','suelta','ocultos','atraviesa','terreno','paredes','tocaElvira','tocaAnimal')


def firma(archivo):
    return hashlib.sha256(archivo.read_bytes()).hexdigest()


def resumen(filas):
    piezas = sorted({k for q in filas for k in q['piezas']})
    return {
        'cuentas':{k:sum(q[k] for q in filas) for k in CAMPOS},
        'porPieza':{k:{m:sum(q['piezas'].get(k,{}).get(m,0) for q in filas)
                       for m in ('atada','suelta')} for k in piezas}
    }


def comparar(origen):
    fuentes = {f.name:firma(f) for f in ARCHIVOS}
    resultado = {'fuentes':fuentes,'plano':10,'fisica_Hz':60,'dibujo':{}}
    for hz in (30,60):
        ficha = resultado['dibujo'][str(hz)] = {}
        def pareja(k):
            return [origen/f/(k+str(hz)+'.json') for f in ('SinApertura','Apertura')]
        def leer(k):
            return [json.loads(p.read_bytes()) for p in pareja(k)]
        def huellas(k):
            return [firma(p) for p in pareja(k)]
        a,b = leer('Poses')
        for q,f in ((a,CTRL),(b,WEB/'ramal.js')):
            assert q['ramal']==firma(f)
            assert all(q[k]==fuentes[k+'.js'] for k in ('motor','figuras','geo'))
            assert q['perfil']==fuentes['contactoMula.js']
            assert q['fisicaHz']==60 and q['dibujoHz']==hz
            assert all(s['datos']['plano']==resultado['plano'] for s in q['series'].values())
        assert a['partida']==b['partida']
        u,v=a['series'],b['series']
        assert u.keys()==v.keys()
        assert all(u[k]['huella']==v[k]['huella'] for k in u)
        assert not any(w['pausa'] for p in (u,v) for w in p.values())
        ficha['Poses']={'series':len(v),'matricesIguales':sum(w['matrices'] for w in v.values()),
            'firmas':huellas('Poses'),'maximos_m':{
                k:max(w[k] for w in v.values()) for k in ('mano','anilla','juntas','pausa')}}
        for guion,n in (('Juego',11),('Cordon',32)):
            a,b = leer(guion)
            assert len(a)==len(b)==n
            cambios=[]
            for q,r in zip(a,b):
                for k in ('k','nombre','cuadros','atada','suelta','ocultos'):
                    assert q[k]==r[k]
                delta = {k:r[k]-q[k] for k in CAMPOS if q[k]!=r[k]}
                if delta:
                    cambios.append({'k':q['k'],'nombre':q['nombre'],'diferencia':delta})
            ficha[guion]={'series':n,'firmas':huellas(guion),
                'sinApertura':resumen(a),'apertura':resumen(b),'diferencias':cambios}
            actual = ficha[guion]['apertura']['cuentas']
            if guion=='Juego':
                assert actual['tocaAnimal']==actual['terreno']==actual['paredes']==0
            print(hz,guion,actual['atraviesa'],actual['terreno'],actual['paredes'],len(cambios))
    return resultado


if __name__=='__main__':
    args=ArgumentParser()
    args.add_argument('carpeta',type=Path)
    args.add_argument('--guardar',action='store_true')
    opciones=args.parse_args()
    informe=comparar(opciones.carpeta)
    if opciones.guardar:
        (D/'Presion.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
