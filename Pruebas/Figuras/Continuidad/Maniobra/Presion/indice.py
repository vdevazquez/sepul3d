"""Agrupa instantes de contacto sin sumar dos veces dos piezas del mismo cuerpo."""
from pathlib import Path
import sys,json,hashlib
raiz=Path(__file__).resolve().parent
entrada=Path(sys.argv[1]) if len(sys.argv)>1 else raiz/'Actual'
referencia=Path(sys.argv[2]) if len(sys.argv)>2 else entrada
salida=Path(sys.argv[3]) if len(sys.argv)>3 else entrada
salida.mkdir(parents=True,exist_ok=True)
def leer(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lugares=leer(raiz/'../../Hilo/Flanco/Lugares.json')['lugares']
origenes={x['k']:x['tras']for x in leer(raiz/'../../../Fernan/Migracion.json')['trazas'] if x['grupo']=='inicial'}
def racha(t,dt):
    if not t:return [0,0,0]
    mejor=[0,0,0];ini=ultimo=t[0]
    for i in sorted(t):
        if i>ultimo+dt:ini=i
        ultimo=i
        n=(i-ini)//dt+1
        if n>mejor[0]:mejor=[n,ini,ultimo]
    return mejor
def subgrupo(key):
    if key=='Elvira/Saya y bajos':return 'Saya'
    if key=='Mula/Brazuelo':return 'Brazuelo'
    if key.startswith('Elvira/'):return 'Resto de Elvira'
    if key.startswith('Mula/'):return 'Resto de la mula'
    return key.split('/')[0]
def cuadros(a,z):
    return [i['i'] for i in a if any(subgrupo(k)in z for k in i['choque'])]
serie={'frecuencias':{},'unidades':'metros, segundos, tics de física de 1/60 s','fuentes':{}}
for hz in [30,60]:
    nombre='Cordon%d.json'%hz
    p=referencia/nombre
    serie['fuentes'][nombre]=sha(p)
    lista=leer(entrada/nombre);control=leer(p)
    assert len(lista)==len(control)==32
    tabla=[]
    for q,c in zip(lista,control):
        for k in ['k','nombre','cuadros','atraviesa','terreno','paredes','tocaAnimal','tocaElvira','ocultos','atada','suelta']:
            assert q[k]==c[k],(q['k'],q['nombre'],k,q[k],c[k])
        datos=q.get('picos',[])
        asentado=origenes.get(q['k'],lugares[q['k']])
        registro={'k':q['k'],'nombre':q['nombre'],'lugar':q['lugar'],'p':asentado['p'],'m':asentado['m'],'ajustado':q['k']in origenes}
        grupos=['Saya','Brazuelo','Resto de Elvira','Resto de la mula','Suelo','Pared']
        ocupacion={x:cuadros(datos,[x])for x in grupos}
        todos=cuadros(datos,grupos[:4])
        assert len(todos)==c['atraviesa'] and len(ocupacion['Suelo'])==c['terreno'] and len(ocupacion['Pared'])==c['paredes']
        registro.update(n=q['cuadros'],cuerpos=len(todos),ocultos=q['ocultos'],ata=q['atada'],suelta=q['suelta'],
         racha=racha(todos,60//hz),maxPared=q['brazo']['profundo']if 'brazo'in q else 0,
         pieza={},pistas=ocupacion,grupos={j:len(v)for j,v in ocupacion.items()})
        for k in sorted(set(v for i in datos for v in i['choque'])):
            d=[s for s in datos if k in s['choque']]
            qmax=max(d,key=lambda s:s['choque'][k]['l'])
            m=qmax['choque'][k]
            registro['pieza'][k]={'n':len(d),'atado':sum(t['atada'] for t in d),'racha':racha([v['i']for v in d],60//hz),
                'primero':d[0]['i'],'ultimo':d[-1]['i'],'maximo':m['l'],'tic':qmax['i'],'tramo':m['tramo']}
            if k!='Suelo' and not k.startswith('Pared/'):registro['pieza'][k]['corte']=m['pt']
        tabla.append(registro)
    serie['frecuencias'][hz]=tabla
    print(hz,'cuadros',sum(n['n']for n in tabla),'cuerpos',sum(n['cuerpos']for n in tabla),'por grupos',*[sum(n['grupos'][k]for n in tabla)for k in grupos])
(salida/'Mapa.json').write_text(json.dumps(serie,ensure_ascii=False,separators=(',',':'))+'\n')
