from pathlib import Path
import sys,json,statistics
raiz=Path(__file__).resolve().parent
def leer(nombre):return json.loads(nombre.read_text())
def s(t):return ('%.3f'%t).rstrip('0').rstrip('.')
def informar(path):
    d=leer(path)
    f=60//d['dibujo']
    t=lambda n:s(n*f/60)
    print(path,d['n'],'cuadros',d['dibujo'],'Hz',d['fin'])
    c=d.get('contacto') or {}
    for k,z in c.get('incidencias',{}).items():
        print('incidencia',k,z['n'],'t',s(z['primero']['t']))
    for k,z in c.get('choques',{}).items():
        print('cruce de malla',k,z['n'],'t',s(z['primero']['t']))
    for grupo in ['distancias','envolventes','maximos']:
        m=c.get(grupo,{})
        print(grupo,*[k+' '+s(v['x'])+'m@'+s(v['i']/60) for k,v in m.items()])
    for tipo in ['cascos','botas']:
        m=c.get(tipo,{})
        if not m:continue
        print(tipo,'apoyos',m['apoyos'],'desliz.',m['deslizamientos'],'peor mm',s(1000*m.get('apoyo',0)),s(1000*m.get('deriva',0)))
    for nombre,z in d['vistas'].items():
        m=z['maximos']
        campos=['delta','contraRostro','contraElvira','tapada0','tapada1','paso0Cara','paso1Cara']
        print(nombre,'±vis',z['oculta'],z['fuera'],*[k+' '+s(m[k]['x'])+'%@'+t(m[k]['n']) for k in campos if m[k]['x']>.001])
    for q in d['gestos']['cambios']:
        print('mando',s(q['instante']),*[k+' '+s(q[k]*100)+'cm' for k in ['manoLocal','anillaLocal','cabezaLocal','hausdorff','cabo','deltaL'] if k in q])
    for k in ['manoLocal','anillaLocal','cabezaLocal','hausdorff','cabo','deltaL','grados_s','saltoAngular']:
        q=d['gestos']['maximos'].get(k)
        if q:print(k,s(q['x']),s(q['t']/60))
if __name__=='__main__':
    for f in sys.argv[1:] or ['Larga/tercera.json']:informar(raiz/f)
