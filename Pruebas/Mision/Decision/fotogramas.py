"""Contrastar la toma codificada con una segunda ejecución del juego en los hitos fotografiados."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
from control import limitar,guardar,sha

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def medida(a,b):
    # SSIM local en celdas no solapadas de 8 × 8, luminancia de 8 bits.
    import numpy as np
    y,x=(i//8 for i in a.shape)
    def celdas(im):
        return im[:8*y,:8*x].reshape(y,8,x,8).transpose(0,2,1,3).reshape(y*x,64)
    ca,cb=celdas(a),celdas(b)
    ma=ca.mean(axis=1)
    mb=cb.mean(axis=1)
    va=ca.var(axis=1)
    vb=cb.var(axis=1)
    cov=((ca-ma[:,None])*(cb-mb[:,None])).mean(axis=1)
    c1,c2=(.01*255)**2,(.03*255)**2
    ssim=(2*ma*mb+c1)*(2*cov+c2)/((ma**2+mb**2+c1)*(va+vb+c2))
    dif=abs(a-b)
    return dict(ssim8=float(np.mean(ssim)),error_medio=float(np.mean(dif)),
        porcentaje_desde_10=float(100*np.mean(dif>=10)))

def comparar(plan,video,copia=None):
    import numpy as np
    from PIL import Image
    ficha=leer(video.with_suffix('.json'))
    guion=leer(plan)
    assert sha(video)==ficha['sha256']
    assert sha(plan)==ficha['plan'] and guion['html']==ficha['html']
    referencia=video if copia is None else copia
    codificada=leer(referencia.with_suffix('.json'))
    if copia:
        assert codificada['original_sha256']==sha(video)
        assert codificada['sha256']==sha(copia)
        assert codificada['cuadros']==ficha['cuadros']
    n=ficha['cuadros']
    w,h=ficha['ancho'],ficha['alto']
    grupos={}
    cambios={}
    # La foto de control puede tomarse tras llegar al punto y antes de
    # abrir un menú, sin que transcurra otro paso. Separar las dos lecturas.
    aperturas={n for n,accion,tecla in guion['entradas'] if accion=='press' and tecla in ('e','h','j','t')}
    for e in guion['eventos']:
        nombre=e['nombre']
        if nombre+'.jpg' not in guion['fotos']:continue
        i=e['cuadro']-ficha['primero']
        anterior=0<i<n and not e['menu'] and e['cuadro'] in aperturas
        fin=i==n and e['cuadro']==guion['cuadros']
        if anterior:
            grupos.setdefault(i,[]).append((e,'panel'))
        if anterior or fin:i-=1
        if not 0<=i<n:continue
        grupos.setdefault(i,[]).append((e,'antes_del_panel' if anterior else 'ultima_imagen' if fin else 'marca'))
    assert grupos,'No se fotografió ningún hito en la ventana elegida.'
    puntos=sorted(grupos)
    filtro='select='+'+'.join('eq(n\\,'+str(i)+')' for i in puntos)
    if copia:filtro+=f',scale={w}:{h}:flags=lanczos'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1',
        '-i',str(referencia),'-map','0:v:0','-vf',filtro,'-fps_mode','passthrough',
        '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    def gris(t):return np.asarray(t,dtype=np.float32) @ np.asarray([.299,.587,.114],dtype=np.float32)
    datos=[]
    cuadros=video.parent/'Cuadros'
    hay_jpeg=cuadros.is_dir()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        for i in puntos:
            buf=p.stdout.read(w*h*3)
            assert len(buf)==w*h*3,i
            real=gris(np.frombuffer(buf,dtype='u1').reshape(h,w,3))
            if hay_jpeg:
                fotograma=cuadros/f'f{i:06}.jpg'
                huella=sha(fotograma)
                assert fotograma.with_suffix('.sha256').read_text().strip()==huella
                with Image.open(fotograma) as img:
                    assert img.size==(w,h)
                    original=gris(img.convert('RGB'))
            for e,uso in grupos[i]:
                nombre=e['nombre']
                f=plan.parent/(nombre+'.jpg')
                assert sha(f)==guion['fotos'][f.name]
                with Image.open(f) as img:
                    assert img.size==(w,h)
                    esperado=gris(img.convert('RGB'))
                r=dict(hito=nombre,cuadro=i,instante_s=i/ficha['fps_salida'],menu=e['menu'],uso=uso,
                    indice_de_marca=e['cuadro']-ficha['primero'],
                    referencia=sha(f),cuadro_rgb_descodificado=hashlib.sha256(buf).hexdigest(),
                    imagen=medida(esperado,real))
                if hay_jpeg:
                    r.update(jpeg=huella,imagen_sobre_jpeg=medida(original,real))
                if uso=='panel':
                    cambios[nombre]=r
                    continue
                area=guion.get('proyecciones',{}).get(nombre,{}).get('panel')
                if area:
                    x,u,y,v=[round(k) for k in area]
                    r['panel']=medida(esperado[y:v,x:u],real[y:v,x:u])
                    if hay_jpeg:r['panel_sobre_jpeg']=medida(original[y:v,x:u],real[y:v,x:u])
                datos.append(r)
        assert not p.stdout.read(1) and p.wait()==0
    return dict(video=sha(referencia),html=ficha['html'],plan=sha(plan),ancho=w,alto=h,
        referencia_jpeg='Se compara también con el JPEG exacto que entró al codificador.' if hay_jpeg else None,
        criterio='Luma de la segunda ejecución frente al vídeo descodificado. SSIM medio de ventanas de 8 × 8 sin solape. Se conservan las animaciones y los mensajes. En una copia de tamaño distinto el vídeo se mide tras devolverlo al tamaño original. El último hito usa la última imagen presentada, un cuadro antes del estado final. Cuando se pulsa E, H, J o T en el mismo paso que una fotografía sin panel, el cuadro anterior muestra la calle. El índice original que ya lleva el panel se conserva en aperturas.',
        hitos=datos,aperturas=cambios)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('video',type=Path)
    p.add_argument('--copia',type=Path)
    p.add_argument('--salida',type=Path)
    op=p.parse_args()
    limitar()
    r=comparar(op.plan,op.video,op.copia)
    if op.salida:guardar(op.salida,r)
    for d in r['hitos']:
        print(d['cuadro'],d['hito'],'· SSIM',round(d['imagen']['ssim8'],5),
            '· panel',round(d['panel']['ssim8'],5) if 'panel' in d else 'sin panel medido')
