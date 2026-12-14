"""Publica los dos lotes autorizados únicamente en la carpeta local de Subida tras pasar las pruebas."""
from pathlib import Path
import hashlib,json,os
R=Path(__file__).resolve().parent
def read(f):return json.loads(Path(f).read_text('utf8'))
def sha(v):return hashlib.sha256(v).hexdigest()
def aprobado():
    prueba=read(R/'Prueba_Three.json');reimporta=read(R/'Reimportacion.json');marcha=read(R/'Vistas_estudio.json')
    assert len(prueba['tomadas'])==7 and all(t['diferencia_maxima_m_o_rad']<.000001 for t in prueba['tomadas'])
    assert marcha['cambios_de_trayectoria']==0 and marcha['nuevos_prismas']==23
    assert all(r['contactos']==r['baja']==0 for r in marcha['recorridos'])
    huellas={'Eulogio':'23d41d38edf8220d36549ae6a4dee437c00ea9add04a13b0ade736262f7f2661',
             'Fernan5':'47150d15a491e24044ec487e709bc609a6c7388228670b956930d0f09a1e79f8'}
    pendientes={}
    for nombre,firma in huellas.items():
        src=R/(nombre+'_estudio');dst=R.parent/(nombre+'_ensayo')
        ficha=read(src.with_suffix('.json'))
        glb=src.with_suffix('.glb').read_bytes()
        assert sha(glb)==prueba[nombre.lower()]==reimporta[nombre]['sha256']==firma
        ficha['control']='Frentes/Ajuste.json';ficha['formas']='Frentes/Formas.json'
        ficha['comprobacion']='Frentes/Prueba_Three.json'
        pendientes[R.parent/ficha['mobiliario']]=(R/ficha['mobiliario']).read_bytes()
        pendientes[dst.with_suffix('.json')]=(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n').encode()
        pendientes[dst.with_suffix('.blend')]=src.with_suffix('.blend').read_bytes()
        pendientes[dst.with_suffix('.glb')]=glb
    for p,b in pendientes.items():assert not p.exists()or p.read_bytes()==b,p
    for p,b in pendientes.items():
        if not p.exists():
            tmp=p.with_name('.'+p.name+'.part')
            tmp.write_bytes(b);os.replace(tmp,p)
        print(p.name,len(b),sha(p.read_bytes())[:12])
if __name__=='__main__':aprobado()
