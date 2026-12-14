"""Traslada el adoquín de la Plaza de España y las losas del Trigo a Unreal.

La misma imagen sRGB conserva en su alfa la rugosidad de gris lineal. Cada paño
tiene su propia métrica. Se resuelven normales DirectX a partir de la altura
lineal, sin desplazar ningún vértice ni modificar el suelo de colisión.
"""
from pathlib import Path
import json
import math
import sys
from png8 import sha,leer,guardar

aqui=Path(__file__).resolve().parent
arte=aqui.parents[1]/'Arte'
def tabla(ruta):
    return json.loads(ruta.read_text(encoding='utf-8'))

def normales(h,w,n,a,b,relieve,repetir):
    """Ejes del PNG en Unreal. Diferencia central periódica o borde constante."""
    normal=bytearray(3*w*n)
    esc_x=relieve*w/(510.*a)
    esc_y=relieve*n/(510.*b)
    zmin=1.
    zmax=0.
    k=0
    izquierda=[(i-1)%w if repetir else max(i-1,0) for i in range(w)]
    derecha=[(i+1)%w if repetir else min(i+1,w-1) for i in range(w)]
    for j in range(n):
        anterior=((j-1)%n if repetir else max(j-1,0))*w
        siguiente=((j+1)%n if repetir else min(j+1,n-1))*w
        for i in range(w):
            x=(h[j*w+izquierda[i]]-h[j*w+derecha[i]])*esc_x
            y=(h[anterior+i]-h[siguiente+i])*esc_y
            z=1./math.sqrt(1.+x*x+y*y)
            normal[k]=round(127.5*(1.+x*z))
            normal[k+1]=round(127.5*(1.+y*z))
            normal[k+2]=round(127.5*(1.+z))
            k+=3
            if z<zmin:zmin=z
            if z>zmax:zmax=z
    return normal,round(zmin,6),round(zmax,6)

def comprobar(normal,h,w,n,a,b,relieve,repetir):
    """Cotejar en el centro y en los cuatro bordes con los dos canales de BC5."""
    dz=relieve/255.
    def cota(i,j):
        if not repetir:
            i,j=max(0,min(i,w-1)),max(0,min(j,n-1))
        return h[(j%n)*w+i%w]*dz
    error=0.
    muestras=0
    for y in range(n):
        columnas=range(w) if y in (0,n-1) else [0,w-1,*range(1,w-1,31)]
        for x in columnas:
            k=3*(y*w+x)
            u=normal[k]/127.5-1.
            v=normal[k+1]/127.5-1.
            t=math.sqrt(1.-u*u-v*v)
            p=(cota(x+1,y)-cota(x-1,y))/(2.*a/w)
            q=(cota(x,y+1)-cota(x,y-1))/(2.*b/n)
            # La normal leída debe ser ortogonal al plano levantado por p y q.
            desviacion=math.acos(min(1.,(t-u*p-v*q)/math.hypot(p,q,1.)))
            error=max(error,math.degrees(desviacion))
            muestras+=1
    assert error<.65
    return muestras,round(error,6)

def preparar(plaza):
    fuentes=arte/'Plaza' if plaza else arte/'Trigo'/'Firme'
    ruta=aqui/('Adoquin.json' if plaza else 'AtlasTrigo.json')
    base='T_Adoquin' if plaza else 'T_Trigo'
    meta=tabla(fuentes/'Texturas.json')
    w,n=meta['w'],meta['h']
    assert (w,n)==((1024,1024) if plaza else (2048,1024))
    if plaza:
        modulo=tabla(fuentes/'Modulos.json')
        assert meta['altura_m']==modulo['relieve_m']
    else:
        assert (meta['ancho_m'],meta['fondo_m'],meta['altura_m'])==(16,8,.006)
    def cargar(nombre):
        archivo=(fuentes/(nombre+'.png')).read_bytes()
        assert sha(archivo)==meta[nombre.lower()]
        color=nombre=='Color'
        return leer(archivo,(w,n),3 if color else 1,'sRGB' if color else 'lineal')
    c,h,r=map(cargar,('Color','Altura','Rugosidad'))
    assert 0<min(r)<max(r)<=255 and min(h)<max(h)
    textura=bytearray(n*w*4)
    for k in range(3):textura[k::4]=c[k::3]
    textura[3::4]=r
    ficha={'origen':meta,'color_rgb8':sha(c),'altura_g8':sha(h),'rugosidad_g8':sha(r),
           'rgba8':guardar(base,textura,(w,n),4,'sRGB'),
           'lectura':'RGB sRGB y alfa de rugosidad lineal. Normales DirectX de altura '+
                     ('periódica' if plaza else 'con borde constante')+'. UV0 en UE desde la esquina superior izquierda.',
           'materiales':{}}
    if plaza:ficha['modulos']=modulo
    else:ficha['losas_sha256']=sha((fuentes/'Losas.json').read_bytes())
    for sector in (('P01','P05') if plaza else ('T01',)):
        rect=meta[sector] if plaza else meta
        a,b=rect['ancho_m'],rect['fondo_m']
        if plaza:
            assert math.isclose(a,modulo['filas']*modulo[sector]['ancho'],abs_tol=1.e-10)
            assert math.isclose(b,modulo['columnas']*modulo[sector]['fondo'],abs_tol=1.e-10)
        normal,bajo,alto=normales(h,w,n,a,b,meta['altura_m'],plaza)
        total,error=comprobar(normal,h,w,n,a,b,meta['altura_m'],plaza)
        nombre=base+('_'+sector if plaza else '')+'_N'
        ficha['materiales'][sector]={'normal_rgb8':guardar(nombre,normal,(w,n),3,'lineal'),
              'z_minima':bajo,'z_maxima':alto,'muestras_xy':total,'error_angular_maximo_grados':error}
    if '--comprobar' in sys.argv:assert tabla(ruta)==ficha
    else:ruta.write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    peor=max(p['error_angular_maximo_grados'] for p in ficha['materiales'].values())
    muestras=sum(p['muestras_xy'] for p in ficha['materiales'].values())
    texto='63 OK  Plaza' if plaza else '70 OK  Atlas T01'
    print(f'{texto} · {w} × {n} muestras, color y rugosidad conservados. '
          f'{muestras} direcciones XY de 8 bits con error máximo de {peor:.4f}° antes de comprimir en motor.')

def canal():
    carpeta=arte/'Subida/Frentes/Bordes/Pavimento'
    meta=tabla(carpeta/'Texturas.json')
    w,n=meta['ancho_px'],meta['alto_px']
    assert (w,n)==(4096,1024)
    assert sha((arte/'Subida/firme.json').read_bytes())==meta['mascara_sha256']
    assert sha((carpeta/'canaleta.js').read_bytes())==meta['shader_sha256']
    assert sha((carpeta/'Bandas_estudio.json').read_bytes())==meta['secciones_sha256']
    def cargar(clave):
        ficha=meta[clave]
        png=(carpeta/ficha['archivo']).read_bytes()
        assert sha(png)==ficha['sha256'] and len(png)==ficha['bytes']
        pix=leer(png,(w,n),ficha['canales'],ficha['espacio'])
        assert sha(pix)==ficha['pixeles_sha256']
        return pix
    color,altura=cargar('rgb'),cargar('altura')
    textura=bytearray(w*n*4)
    for i in range(3):textura[i::4]=color[i::3]
    textura[3::4]=bytes([round(.66*255)])*(w*n)
    relieve=meta['altura']['escala_mm']*.001
    a,b=meta['ancho_m'],meta['alto_m']
    normal,bajo,alto=normales(altura,w,n,a,b,relieve,False)
    total,error=comprobar(normal,altura,w,n,a,b,relieve,False)
    resultado={'origen':meta,'color_rgb8':sha(color),'altura_g8':sha(altura),
               'rgba8':guardar('T_Canal',textura,(w,n),4,'sRGB'),
               'normal_rgb8':guardar('T_Canal_N',normal,(w,n),3,'lineal'),
               'rugosidad':.66,'z_minima':bajo,'z_maxima':alto,
               'lectura':'ES01. U y V de uv_png_desde_arriba. RGB sRGB, rugosidad en alfa, normal DirectX. Sin repetición.',
               'muestras_xy':total,'error_angular_maximo_grados':error}
    destino=aqui/'AtlasCanal.json'
    if '--comprobar' in sys.argv:assert tabla(destino)==resultado
    else:destino.write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'91 OK  Canal de la Subida · {w} × {n} muestras. Relieve {1000*relieve:.0f} mm sin desplazamiento. '
          f'{total} direcciones XY con error máximo de {error:.4f}° antes de comprimir.')

if __name__=='__main__':
    if '--canal' not in sys.argv:
        if '--trigo' not in sys.argv:preparar(True)
        preparar(False)
    if '--trigo' not in sys.argv:canal()
