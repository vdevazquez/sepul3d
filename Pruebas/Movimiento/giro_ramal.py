"""Dos tomas intactas del Trigo y una repetición para examinar el ramal.

Parte de dos registros de toma_ramal.py. No interpola, cambia ni pinta
ninguna imagen. Los rótulos van en el espacio exterior a los dos lienzos.
"""
import argparse,hashlib,json,math,os,subprocess,tempfile
from pathlib import Path
from itertools import groupby

def firma(b):
    return hashlib.sha256(b).hexdigest()

def leer(ruta):
    v=json.loads((ruta/'Registro.json').read_text(encoding='utf-8'))
    h=hashlib.sha256()
    info=v['inicio']
    assert info['hz']==60 and info['tramo']=='ramalI145'
    assert info['desde']==91 and info['hasta']==330
    assert info['ajustes']['lienzo']==[640,432]
    assert not v['errores']
    assert len(v['cuadros'])==330
    for i,f in enumerate(v['cuadros'][90:]):
        bloque=(ruta/f'f{i:04}.jpg').read_bytes()
        assert firma(bloque)==f['sha256'],(ruta,i)
        h.update(bloque)
        assert f['i']==91+i and abs(f['t']-(i+91)/60)<1e-6
    assert h.hexdigest()==v['hash_fotos']
    return v

def cod(i):
    # Cambios de ASS en centésimas, entre dos tiempos de presentación.
    t=max(0,round((i-.5)*100/60))
    return f'0:{t//6000:02}:{t//100%60:02}.{t%100:02}'

def comparar(a,b,salida):
    v=[leer(a),leer(b)]
    i,j=[m['inicio']for m in v]
    for k in ('guion','ajustes','pasos','navegador'):
        assert i[k]==j[k],k
    filas=[m['cuadros']for m in v]
    for p,q in zip(*filas):
        for k in ('i','t','teclas','p','m','arrastre','ramal','zoom','elvira','mula'):
            assert p[k]==q[k],k
        assert math.dist(p['ojo'],q['ojo'])<1e-8
        assert abs(p['rumbo']-q['rumbo'])<1e-8 and abs(p['pitch']-q['pitch'])<1e-8
    cambiado=[z for z in range(91,331)if filas[0][z-1]['sha256']!=filas[1][z-1]['sha256']]
    oculto=[[p['i'] for p in f if p['ramal'] and not p['cuerda']] for f in filas]
    assert oculto[0]==list(range(185,262))
    assert not oculto[1]
    # La repetición usa cuatro copias de cada cuadro sin interpolación temporal.
    secuencia=list(range(91,331))+[k for k in range(146,296)for _ in range(4)]
    n=len(secuencia)
    base='122B2B'
    tinta='FFF5DF'
    oro='FFCD81'
    verde='8DE2C1'
    coral='F4A585'
    gris='A7BEBD'
    ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1312','PlayResY: 672',
        'ScaledBorderAndShadow: yes','YCbCr Matrix: TV.709','[V4+ Styles]',
        'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
        'Style: t,Noto Sans,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1',
        '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    def texto(x,y,valor,tam=28,color=tinta,bold=0,an=5,ini=0,fin=None,fuente='Noto Sans'):
        c=color[4:]+color[2:4]+color[:2]
        alineacion=rf'{{\an{an}\pos({x},{y})\fn{fuente}\fs{tam}\b{bold}\1c&H{c}&}}'
        ass.append(f'Dialogue: 0,{cod(ini)},{cod(n if fin is None else fin)},t,,0,0,0,,{alineacion}{valor}')
    filtros=[]
    def caja(x,y,an,al,c,si=None):
        f=f'drawbox=x={x}:y={y}:w={an}:h={al}:color=0x{c}:t=fill'
        if si:f+=":enable='"+si+"'"
        filtros.append(f)
    def bloques(fn):
        ini=0
        for estado,g in groupby(secuencia,key=fn):
            fin=ini+sum(1 for _ in g)
            yield estado,ini,fin
            ini=fin
        assert ini==n
    texto(24,30,'Plaza del Trigo',34,tinta,0,4,fuente='Noto Serif')
    texto(654,31,'EL RAMAL DE LA MULA',24,oro,1)
    texto(1287,30,'Velocidad de juego',25,tinta,1,6,0,240)
    texto(1287,30,'Repetición   × 0,25',25,oro,1,6,240)
    caja(12,56,1288,2,'36514D')
    for k,(letra,nombre,color) in enumerate([('A','Pisadas',oro),('B','Prueba de continuidad',verde)]):
        x=12+648*k
        caja(x,68,34,32,color)
        texto(x+17,83,letra,28,base,1)
        texto(x+47,83,nombre,27,tinta,1,4)
        for estado,ini,fin in bloques(lambda z:0 if not filas[k][z-1]['ramal'] else 2 if filas[k][z-1]['cuerda'] else 1):
            texto(x+632,84,['Antes de recoger','Ramal oculto','Ramal en escena'][estado],25,[gris,coral,verde][estado],1,6,ini,fin)
            caja(x,542,640,4,[gris,coral,verde][estado],f'between(n,{ini},{fin-1})')
    def consigna(z):
        if z<=145:return 'W + Mayús   ·   Acercarse a la mula'
        if z<158:return 'Soltar las teclas'
        if z==158:return 'R   ·   Recoger el ramal'
        if z<204:return 'R   ·   Ramal recogido      /      Arrastrar y alejar la cámara'
        return 'A   ·   Echar a andar con la mula'
    for s,ini,fin in bloques(consigna):
        texto(22,578,s,29,tinta,1,4,ini,fin)
    texto(1074,578,'Paso',24,gris,0,6)
    for z,ini,fin in bloques(lambda z:z):
        texto(1150,578,str(z),27,tinta,1,6,ini,fin,'DejaVu Sans Mono')
        texto(1287,578,(f'{z/60:.2f} s').replace('.',','),27,oro,1,6,ini,fin,'DejaVu Sans Mono')
    caja(14,605,1284,2,'36514D')
    for estado,ini,fin in bloques(lambda z:0 if z<185 else 1 if z<262 else 2):
        rotulo=['Fíjate en la anilla de la cabezada al girar hacia el muro.',
                'La mano queda fuera de campo. En B la cuerda sigue hasta el borde inferior.',
                'La cámara vuelve a abrirse y Elvira entra de nuevo en el plano.'][estado]
        texto(655,635,rotulo,28,verde if estado==1 else tinta,0,5,ini,fin,fuente='Noto Serif')
    graph='[0:v]pad=652:672:12:110:0x'+base+'[a];[1:v]pad=660:672:8:110:0x'+base+'[b];[a][b]hstack=inputs=2:shortest=1,setsar=1,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,'+','.join(filtros)+',ass=bandas.ass[v]'
    salida=salida.absolute()
    salida.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory()as d:
        (Path(d)/'bandas.ass').write_text('\n'.join(ass)+'\n',encoding='utf-8')
        inicio=['ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','1']
        for k,carpeta in enumerate((a,b)):
            for fi,z in enumerate(secuencia):
                os.symlink(carpeta.absolute()/f'f{z-91:04}.jpg',Path(d)/f'{k}_{fi:04}.jpg')
            inicio+=['-threads','1','-framerate','60','-i',f'{k}_%04d.jpg']
        subprocess.run(inicio+['-filter_complex',graph,'-map','[v]','-frames:v',str(n),
           '-c:v','libx264','-preset','medium','-crf','18','-maxrate','5100k','-bufsize','5400k',
           '-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           '-pix_fmt','yuv420p','-an','-movflags','+faststart',str(salida)],cwd=d,check=True)
    s=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,pix_fmt','-of','json',str(salida)]))
    assert len(s['streams'])==1
    p=s['streams'][0]
    assert p['codec_name']=='h264'and p['width']==1312 and p['height']==672 and p['pix_fmt']=='yuv420p'
    assert int(p['nb_frames'])==n and p['avg_frame_rate']=='60/1' and abs(float(p['duration'])-n/60)<1e-5
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(salida),'-f','null','-'],check=True)
    nota={'tomas':[dict(inicio=u['inicio'],jpegConcatenados=u['hash_fotos'])for u in v],
          'video':p,'bytes':salida.stat().st_size,'sha256':firma(salida.read_bytes()),
          'pasosConJpegDistinto':cambiado,'sinCuerda':oculto,'avance':[91,330],'repeticion':[146,295,4]}
    salida.with_suffix('.json').write_text(json.dumps(nota,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(nota['video'],nota['bytes'],nota['sha256'])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('izquierda','derecha','salida'):a.add_argument(k,type=Path)
    args=a.parse_args()
    comparar(args.izquierda,args.derecha,args.salida)
