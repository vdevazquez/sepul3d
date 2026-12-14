"""Empaquetar el visor sin modificar los ocho PNG del prototipo."""
import json,re,base64,hashlib,sys
from pathlib import Path
R=Path(__file__).resolve().parent
def data(n):return json.loads((R/n).read_bytes())
def tablas():
    prev=data('../Vistas_portico.json')['tomas']+data('../Prueba_Three_nativo.json')['tomadas']
    old={v.get('nombre',v.get('id')):v for v in prev}
    old['Diagonal']=data('Vistas_ambos.json')['tomas']['Diagonal']
    new=data('Vistas_integrado.json')['tomas']
    for clave in ['Levante','PI47','Reja_E','Diagonal']:
        b=old[clave];a=new[clave]
        assert max(abs(x-y)for x,y in zip(a['pose'],b['pose']))<3e-6
        yield (('Vistas/Diagonal_ambos.png' if clave=='Diagonal' else f'../Capturas/{clave}_nativo.png'),b)
        yield (f'Vistas/{clave}_integrado.png',a)
def portable():
    h=(R/'Cotejo.html').read_text()
    mapa=dict(tablas())
    links=re.findall(r'''["']((?:\.\./Capturas|Vistas)/[a-zA-Z0-9_]+\.png)["']''',h)
    assert len(links)==len(mapa)==8 and set(links)==set(mapa)
    for route in links:
        b=(R/route).read_bytes()
        assert hashlib.sha256(b).hexdigest()==mapa[route]['png_sha256']
        h=h.replace(route,'data:image/png;base64,'+base64.b64encode(b).decode())
    return h.encode()
if __name__=='__main__':
    out=Path(sys.argv[1])
    assert out.name=='Levante.html'
    s=portable()
    assert len(s)<10485760
    out.write_bytes(s)
    print('Cotejo en ocho PNG',len(s),hashlib.sha256(s).hexdigest())
