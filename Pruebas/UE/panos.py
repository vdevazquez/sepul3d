"""Paños con escalas propias. Se conserva el orden superior del texel.
Los mapas no desplazan la geometría ni los límites de la partida.
"""
from pathlib import Path
import math
import json
import sys
from png8 import leer,guardar,sha
from adoquin import normales,comprobar

aqui=Path(__file__).resolve().parent
arte=aqui.parents[1]/'Arte'
def ficha(p):
    return json.loads(p.read_bytes())

def escribir(nombre,d):
    f=aqui/(nombre+'.json')
    if '--comprobar' in sys.argv:assert ficha(f)==d
    else:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def piedra(base,tipo):
    origen=base/tipo
    meta=ficha(origen/'Mapas.json')
    w,n=meta['tamano_px']
    a,b=meta['ancho_m'],meta['fondo_m']
    repetir=meta['repetir']
    assert meta['directorio']==tipo and (w,n)==(1024,1024)
    assert repetir==(tipo=='Torreones')
    def importar(nombre,etiqueta,canales):
        blob=(origen/nombre).read_bytes()
        assert sha(blob)==meta['sha256'][nombre]
        datos=leer(blob,(w,n),canales)
        assert sha(datos)==meta['texeles_desde_arriba'][etiqueta]
        return datos
    color=importar('Color.png','Color_RGB8',3)
    altura=importar('Altura.png','Altura_L8',1)
    relieve=meta['relieve_m']
    normal,bajo,alto=normales(altura,w,n,a,b,relieve,repetir)
    muestras,peor=auditar(normal,altura,w,n,a,b,relieve,repetir)
    color_ue=guardar('T_'+tipo,color,(w,n),3,'lineal')
    normal_ue=guardar('T_'+tipo+'_N',normal,(w,n),3,'lineal')
    escribir(tipo,dict(origen=meta,color_lineal_rgb8=color_ue,normal_rgb8=normal_ue,
        z_minima=bajo,z_maxima=alto,muestras_xy=muestras,error_angular_maximo_grados=peor,
        material='M_'+tipo,lectura='RGB lineal multiplicado por el color del vértice. Rugosidad 0,90. '
        'Normal DirectX, orientación glTF y ninguna alteración de la posición.'))
    print(f'   {tipo} · {w} × {n} texeles, {a:g} × {b:g} m, mínimo Z {bajo:g}. '
          f'{muestras} normales antes de comprimir, máximo {peor:g}°.')

def auditar(normal,h,w,n,a,b,relieve,repetir):
    # Contrastar el plano de diferencias centrales con la reconstrucción
    # de Z de los dos canales. Se prueban todos los bordes y el interior.
    def cota(i,j):
        if not repetir:i,j=max(0,min(i,w-1)),max(0,min(j,n-1))
        return h[(j%n)*w+i%w]*relieve/255.
    error=0.
    total=0
    for j in range(n):
        for i in range(w):
            k=3*(j*w+i)
            u=normal[k]/127.5-1.
            v=normal[k+1]/127.5-1.
            # En el formato normal del motor solo quedan X e Y. Un canto que
            # pierda Z al cuantizar ambos canales ya no ofrece dirección fiable.
            assert u*u+v*v<1., (i,j)
            z=math.sqrt(1.-u*u-v*v)
            p=(cota(i+1,j)-cota(i-1,j))/(2.*a/w)
            q=(cota(i,j+1)-cota(i,j-1))/(2.*b/n)
            coseno=(z-u*p-v*q)/(math.hypot(u,v,z)*math.hypot(p,q,1.))
            error=max(error,math.degrees(math.acos(min(1.,coseno))))
            total+=1
    assert total==w*n and error<2.,error
    return total,round(error,6)

def pavimento(ba):
    sector='BA01' if ba else 'T02'
    carpeta=arte/('Calzada/Adoquin' if ba else 'Referencias/Pavimentos')
    meta=ficha(carpeta/'Texturas.json')
    w,n=meta['w'],meta['h']
    a,b,relieve=meta['ancho_m'],meta['fondo_m'],meta['altura_m']
    if ba:
        ejes=carpeta/'Hiladas.json'
        assert a==b==ficha(ejes)['periodo'] and w==n
    else:
        ejes=carpeta/'Modulo.json'
        assert (w,n,a,b,relieve)==(2048,1024,24,12,.009)
        assert ficha(ejes)['id']=='T02'
    def importar(nombre):
        archivo=(carpeta/(nombre+'.png')).read_bytes()
        assert sha(archivo)==meta[nombre.lower()]
        c=nombre=='Color'
        return leer(archivo,(w,n),3 if c else 1,'sRGB' if c else 'lineal')
    color,h,r=map(importar,('Color','Altura','Rugosidad'))
    assert 0<min(r)<max(r)<=255 and min(h)<max(h)
    textura=bytearray(n*w*4)
    for k in range(3):textura[k::4]=color[k::3]
    textura[3::4]=r
    normal,bajo,alto=normales(h,w,n,a,b,relieve,ba)
    total,error=comprobar(normal,h,w,n,a,b,relieve,ba)
    tipo='Barbacana' if ba else 'Carcel'
    resumen=dict(origen=meta,color_rgb8=sha(color),altura_g8=sha(h),rugosidad_g8=sha(r),
        ejes_sha256=sha(ejes.read_bytes()),lectura='Color sRGB, rugosidad en alfa y normal DirectX en resolución de origen.',
        material='M_Adoquin_BA01' if ba else 'M_Losas_T02',
        rgba8=guardar('T_'+tipo,textura,(w,n),4,'sRGB'),
        normal_rgb8=guardar('T_'+tipo+'_N',normal,(w,n),3,'lineal'),
        z_minima=bajo,z_maxima=alto,muestras_xy=total,error_angular_maximo_grados=error)
    escribir(tipo,resumen)
    print(f'   {sector} · {w} × {n} texeles, {a:g} × {b:g} m. '
          f'{total} normales antes de comprimir, máximo {error:g}°.')

if __name__=='__main__':
    base=arte/'Geometria/Castillo/Materiales'
    for tipo in ('Regidor','Torreones'):piedra(base,tipo)
    pavimento(False)
    pavimento(True)
