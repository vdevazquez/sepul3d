"""Calcular una única película por grupos consecutivos sin empalmar vídeo ni sonido."""
import argparse,json,sys,subprocess,time
sys.dont_write_bytecode=True
from pathlib import Path
from control import D,guardar,limitar,sha
import intervalo

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def calcular(op):
    plan=leer(op.plan)
    assert plan['apta'] and plan['html']==sha(op.juego)
    assert op.grupo>=8,'El grupo ha de contener al menos el solape de ocho imágenes.'
    raiz=op.destino.resolve()
    fps=plan['fps_salida']
    base,a,b=intervalo.elegir(plan,op)
    total=b-a
    mp4=raiz/(base+'.mp4')
    memoria=raiz/'Calculo.json'
    historial=leer(memoria) if memoria.exists() else []
    cmd=[sys.executable,'-B',str(D/'filmar.py'),str(op.juego),plan['ruta'],str(raiz),
        '--plan',str(op.plan),'--fps',str(fps),'--ancho',str(plan['ancho']),'--alto',str(plan['alto'])]
    if op.piloto:cmd+=['--piloto',str(op.piloto)]
    if op.tramo:cmd+=['--tramo',op.tramo]
    if op.partida:cmd+=['--partida',str(op.partida)]
    if op.sin_msaa:assert not plan['ajustes']['msaa'],'El control se hizo con MSAA.'
    if not plan['ajustes']['msaa']:cmd+=['--sin-msaa']
    while not mp4.exists():
        inicio=len(list((raiz/'Cuadros').glob('*.jpg')))
        assert inicio<=total
        paso=cmd.copy()
        if (raiz/'Configuracion.json').exists():paso+=['--reanudar']
        faltan=min(op.grupo,total-inicio)
        if faltan:paso+=['--limite',str(faltan)]
        t=time.monotonic()
        print('Tramo de cálculo',inicio,'a',inicio+faltan-1,'·',total,'imágenes en total.',flush=True)
        subprocess.run(paso,check=True)
        avance=leer(raiz/'Avance.json')
        assert avance['total']==total and avance['cuadros']==inicio+faltan
        if inicio:
            cont=avance['reanudaciones'][-1]
            assert cont['previos']==inicio and len(cont['coinciden'])==min(8,inicio)
            assert all(cont['coinciden'][-5:])
            if historial and historial[-1]['avance']['cuadros']==inicio:
                assert cont['continuidad']==historial[-1]['estado']
        assert mp4.exists()==(inicio+faltan==total)
        historial.append(dict(inicio=inicio,obtenidos=faltan,segundos=round(time.monotonic()-t,2),
                              avance=avance,estado=None if mp4.exists() else leer(raiz/'Pausa.json')))
        guardar(memoria,historial)
    ficha=leer(mp4.with_suffix('.json'))
    assert ficha['plan']==sha(op.plan) and ficha['cuadros']==total and ficha['sha256']==sha(mp4)
    print('Película terminada.',mp4,'·',total,'imágenes.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('juego',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--grupo',type=int,default=3600)
    intervalo.opciones(p)
    p.add_argument('--partida',type=Path)
    p.add_argument('--sin-msaa',action='store_true')
    limitar()
    calcular(p.parse_args())
