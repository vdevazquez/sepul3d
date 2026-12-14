"""Publicación local del lote Cierre aprobado. El patio y sus prismas se mantienen en el estudio."""
from pathlib import Path
import json,hashlib,os
B=Path(__file__).resolve().parent
def read(n):return json.loads((B/n).read_text('utf8'))
def digest(b):return hashlib.sha256(b).hexdigest()
def promover():
    visto=read('Prueba_Three.json');prim=read('Reimportacion.json')['Cierre']
    zona=read('Recinto.json'); marcha=read('Cierre/Vistas_estudio.json')
    f=read('Cierre_estudio.json');p=read('Paso_exterior.json')
    assert set(f['sobre_parte'])=={506,507} and not f['sustituye_visual']
    sha='5b1d954121409c66a8978ce70fa154ea2964e6546cef71477df2986db9995aa2'
    assert visto['cierre']==prim['sha256']==sha==digest((B/'Cierre_estudio.glb').read_bytes())
    assert len(visto['tomadas'])==8 and all(m['diferencia_maxima_m_o_rad']<.000001 for m in visto['tomadas'])
    assert len(marcha['recorridos'])==8 and marcha['cambios_de_trayectoria']==0 and marcha['nuevos_prismas']==48
    assert all(not q['contactos']and not q['baja']for q in marcha['recorridos'])
    assert len(p['resultados'])==134 and all(q['contacto_cierre'] is not None and not q['penetraciones']and not q['camaras']for q in p['resultados'])
    assert zona['prismas_sha256']==digest((B/f['mobiliario']).read_bytes())
    f.update(proyecto='Subida El Salvador · cierre de lectura frente a 0506 y 0507',
             comprobacion='Frentes/Bordes/Cierre/Vistas_estudio.json',recinto='Frentes/Bordes/Recinto.json')
    for k in ['mobiliario','medicion','geometria']:f[k]='Frentes/Bordes/'+f[k]
    lotes={'json':(json.dumps(f,indent=2,ensure_ascii=False)+'\n').encode()}
    for ext in ['blend','glb']:lotes[ext]=(B/('Cierre_estudio.'+ext)).read_bytes()
    for ext,b in lotes.items():
        p=B.parents[1]/('Cierre_ensayo.'+ext)
        assert not p.exists()or p.read_bytes()==b,p
    for ext,b in lotes.items():
        p=B.parents[1]/('Cierre_ensayo.'+ext)
        if not p.exists():
            temp=p.with_name('.'+p.name+'.part')
            temp.write_bytes(b);os.replace(temp,p)
        print(p.name,digest(p.read_bytes()))
    print('prismas_cierre.json',zona['prismas_sha256'])
if __name__=='__main__':promover()
