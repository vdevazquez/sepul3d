"""Comparación de las parejas del ensayo inicial y su incorporación en H06."""
from pathlib import Path
import hashlib,json,numpy as np,sys
from PIL import Image
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def comparar(R):
    ref=json.loads((D/'Vistas_apoyo.json').read_bytes());nuevo=json.loads((R/'Vistas_apoyo.json').read_bytes())
    assert ref['sha256_estudio']==nuevo['sha256_estudio']==sha(D/'Visible.json')
    assert ref['resolucion']==nuevo['resolucion']
    out=dict(copia_h06=nuevo['sha256'],ensayo=ref['sha256'],malla=nuevo['sha256_estudio'],chromium=nuevo['chromium'],resolucion=nuevo['resolucion'],parejas={})
    for modo in ['Prueba','Perfil']:
        u=ref['variantes'][modo];v=nuevo['variantes'][modo]
        assert u['cobertura']==v['cobertura']
        q={};out['parejas'][modo]=dict(modelos=[u['modelos'],v['modelos']],caras=[u['caras'],v['caras']],cobertura=v['cobertura'],controles=q)
        for k,base in u['imagenes'].items():
            otra=v['imagenes'][k]
            for field in ('pasos','camara','p','progresiva','rumbo','sol','fov','escena','hora_solar','modo'):
                assert base[field]==otra[field]==nuevo['variantes']['Perfil']['imagenes'][k][field]
            png1=D/'Apoyo'/base['nombre'];png2=R/'Apoyo'/otra['nombre']
            assert sha(png1)==base['sha256']and sha(png2)==otra['sha256']
            e=np.max(np.abs(np.array(Image.open(png1),'i2')-np.array(Image.open(png2),'i2')),axis=-1)
            y,x=np.nonzero(e)
            limites=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]if len(x)else None
            q[k]=dict(sha256_h06=sha(png2),pose_igual=True,pixeles_diferentes=int((e>0).sum()),mayores_8=int((e>8).sum()),
                    limites_px=limites,maximo=int(e.max()),triangulos=otra['triangulos'],dibujos=otra['dibujos'])
            print(modo,k,len(x),limites)
    (D/'Cotejo_H06.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':comparar(Path(sys.argv[1]))
