"""Comparar transferencia al comienzo de la marcha y postura central antes y después de conservar el talón."""
import argparse,hashlib,json,math,os
from pathlib import Path
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
def leer(f):return json.loads(Path(f).read_bytes())
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def muestra(q,j):
    k=13+12*j
    return q[k],q[k+1:k+4]
def delta(a,b):
    return [x-y for x,y in zip(a,b)]
def medidas(q,seleccion):
    valores={}
    def registrar(campo,x,i,pie):
        if campo not in valores or valores[campo][0]<x:valores[campo]=[x,i,pie,q[i][1]]
    for i,r in enumerate(q):
        if i<1 or not seleccion(r[1])or not seleccion(q[i-1][1]):continue
        registrar('cabeza_mm',1000*abs(r[9]-q[i-1][9]),i,-1)
        for pie in [0,1]:
            f,a=muestra(q[i],pie)
            g,b=muestra(q[i-1],pie)
            registrar('flexion_grados',abs(f-g),i,pie)
            registrar('tobillo_mm',1000*math.dist(a,b),i,pie)
            if i>=2 and seleccion(q[i-2][1]):
                _,c=muestra(q[i-2],pie)
                registrar('segunda_diferencia_mm',1000*math.dist(delta(a,b),delta(b,c)),i,pie)
    for v in valores.values():v[0]=round(v[0],5)
    return valores
def comparar(anterior,nuevo):
    examenes=[leer(p/'Cuerpo.json')for p in (anterior,nuevo)]
    assert examenes[0]['fuentes']==examenes[1]['fuentes']
    m=leer(D/'Perfil_recta.json')['modulos']['10']
    t0=m['s_inferior']-.35
    t1=m['s_superior']+.51
    res=dict(fuentes=examenes[1]['fuentes'],programa=sha(__file__),orden='Cada máximo se registra como [magnitud, muestra final, índice de pie o −1 para la cabeza, T]. Diferencias finitas a 60 Hz. Centro entre los cambios de pendiente del perfil. Entrada hasta 35 cm antes del primer canto al subir y 51 cm antes del último al bajar.',
             extremos=[t0,t1],pruebas=[{k:v for k,v in x['estudio'].items()if k in ['pasaje.mjs','medir_ladera.mjs']}for x in examenes],comparaciones=[])
    for d in (1,-1):
        for ritmo in ('andar','correr'):
            f='T_n10_'+str(d)+'_0_'+ritmo+'.json'
            a,b=[leer(p/f)for p in (anterior,nuevo)]
            assert len(a)==len(b) and all(v[:8]==w[:8]for v,w in zip(a,b))
            zona=lambda t:t<t0 if d>0 else t>t1
            central=lambda t:m['s_inferior']-.5*m['huella']<=t<=m['s_superior']+.5*m['huella']
            control={'dir':d,'ritmo':ritmo,'poses':len(a),'misma_raiz_y_ritmo':True}
            for k,serie in [('previo',a),('propuesta',b)]:
                control[k]=dict(entrada=medidas(serie,zona),centro=medidas(serie,central),completo=medidas(serie,lambda t:True))
            control['max_diferencia_flexion_central_grados']=round(max(abs(muestra(r,pie)[0]-muestra(s,pie)[0])for r,s in zip(a,b)if central(r[1])for pie in [0,1]),5)
            def flexion(v):return sorted(muestra(v,pie)[0]for pie in [0,1])
            control['max_diferencia_flexion_sin_lado_grados']=round(max(abs(x-y)for r,s in zip(a,b)if central(r[1])for x,y in zip(flexion(r),flexion(s))),5)
            res['comparaciones'].append(control)
            print(d,ritmo,control['previo']['entrada']['flexion_grados'],control['propuesta']['entrada']['flexion_grados'],control['propuesta']['entrada']['segunda_diferencia_mm'])
    (SAL/'Entrada.json').write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('anterior',type=Path);p.add_argument('nuevo',type=Path)
    a=p.parse_args()
    comparar(a.anterior,a.nuevo)
