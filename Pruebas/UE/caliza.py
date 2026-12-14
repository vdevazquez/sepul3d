"""Empaquetado lineal de la textura de caliza y derivación de la normal DirectX.

Usa dos mapas periódicos de caliza y el paño único de Barbacana. La geometría no cambia. RGB8 sin
curva de transferencia. El canal verde sigue el crecimiento de V en glTF y UE.
"""
from pathlib import Path
import json
import math
import sys
from png8 import sha,leer,guardar

aqui=Path(__file__).resolve().parent
fuentes=aqui.parents[1]/'Arte'/'Luz'/'Caliza'
N=768
M=1024
def fuente(tipo,nombre,meta):
    d=(fuentes/(tipo+'_'+nombre+'.png')).read_bytes()
    assert sha(d)==meta[nombre.lower()]
    return leer(d,N)

def vecino(i,n,repetir):
    return i%n if repetir else min(n-1,max(0,i))

def pesos(i,n,repetir):
    # Centros de texel (i+.5)*3/4-.5. Pesos exactos con denominador 8.
    j,k=divmod(6*i-1,8)
    return vecino(j,n,repetir),vecino(j+1,n,repetir),8-k,k
def preparar(tipo):
    meta=json.loads((fuentes/(tipo+'.json')).read_text(encoding='utf-8'))
    assert meta['n']==N and meta['periodo_m']==3
    assert (meta['relieve_m'],meta.get('multiplicador',1.))==(
        (.054,1.) if tipo=='Caliza' else (.008,1.12))
    color=fuente(tipo,'Color',meta)
    altura=fuente(tipo,'Altura',meta)
    assert altura[0::3]==altura[1::3]==altura[2::3]
    h=altura[0::3]
    pix,normales,menor,mayor=ampliar(color,h,N,N,meta['relieve_m'],meta['periodo_m'],True)
    guardar_piedra(tipo,meta,pix,normales,menor,mayor)

def ampliar(color,h,w,n,relieve,ancho,repetir):
    assert w%3==0 and n%3==0 and len(color)==3*w*n and len(h)==w*n
    pix=bytearray((4*w//3)*(4*n//3)*3)
    normales=bytearray(len(pix))
    columnas=[pesos(i,w,repetir) for i in range(4*w//3)]
    filas=[pesos(i,n,repetir) for i in range(4*n//3)]
    laterales=[(vecino(i-1,w,repetir),vecino(i+1,w,repetir)) for i in range(w)]
    # La derivada se calcula antes de ampliar. Igual escala métrica en ambos ejes.
    coef=relieve*w/(2.*255.*ancho*64.)
    dx,dy=[],[]
    for v in range(n):
        anterior=vecino(v-1,n,repetir)*w
        siguiente=vecino(v+1,n,repetir)*w
        for u,(izq,der) in enumerate(laterales):
            dx.append(h[v*w+izq]-h[v*w+der])
            dy.append(h[anterior+u]-h[siguiente+u])
    if repetir:assert sum(dx)==sum(dy)==0
    pos=0
    menor=1.
    mayor=0.
    for y,t,ya,yb in filas:
        for x,s,xa,xb in columnas:
            a,b,c,d=y*w+x,y*w+s,t*w+x,t*w+s
            p,q,r,s2=xa*ya,xb*ya,xa*yb,xb*yb
            du=(p*dx[a]+q*dx[b]+r*dx[c]+s2*dx[d])*coef
            dv=(p*dy[a]+q*dy[b]+r*dy[c]+s2*dy[d])*coef
            z=1./math.sqrt(1.+du*du+dv*dv)
            for k,normal in enumerate((du*z,dv*z,z)):
                pix[pos+k]=(p*color[3*a+k]+q*color[3*b+k]+r*color[3*c+k]+s2*color[3*d+k]+32)//64
                normales[pos+k]=round((1.+normal)*127.5)
            menor=min(menor,z)
            mayor=max(mayor,z)
            pos+=3
    assert 0<menor<mayor<=1.
    return pix,normales,menor,mayor

def guardar_piedra(tipo,meta,pix,normales,menor,mayor):
    tabla={'origen':meta,'lado_UE':M,'normal':'DirectX, derivadas centrales periódicas, sin desplazamiento',
           'z_minima':round(menor,6),'z_maxima':round(mayor,6),
           'rgb8_color_sha256':guardar('T_'+tipo,pix,M),'rgb8_normal_sha256':guardar('T_'+tipo+'_N',normales,M)}
    ruta=aqui/(tipo+'.json')
    if '--comprobar' in sys.argv:assert json.loads(ruta.read_text(encoding='utf-8'))==tabla
    else:ruta.write_text(json.dumps(tabla,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    numero=41 if tipo=='Caliza' else 75
    print(f"{numero} OK  {tipo} · {N} × {N} píxeles periódicos, {M} × {M} para mipmaps. "
          f"Normal derivada de {meta['relieve_m']*1000:.0f} mm, color ×{meta.get('multiplicador',1.):.2f} y 3 m de periodo.")
def muro():
    carpeta=aqui.parents[1]/'Arte'/'Geometria'/'Barbacana'/'Muro'
    meta=json.loads((carpeta/'Mapas.json').read_text(encoding='utf-8'))
    for nombre,huella in meta['sha256'].items():
        assert sha((carpeta/nombre).read_bytes())==huella
    w,n=meta['tamano_px']
    assert (w,n)==(2048,1024) and (meta['ancho_m'],meta['fondo_m'])==(88/3,44/3)
    assert (meta['relieve_m'],meta['cota_inferior_m'],meta['coeficiente_color_sRGB'])==(.058,75.5,'b4ad9f')
    color=leer((carpeta/'Color.png').read_bytes(),(w,n))
    h=leer((carpeta/'Altura.png').read_bytes(),(w,n),1)
    # La versión de continuidad conserva el paso de muestra y ya tiene
    # dimensiones de potencia de dos. No se remuestrea una segunda vez.
    from adoquin import normales as generar_normales
    pix=color
    normales,zmin,zmax=generar_normales(h,w,n,meta['ancho_m'],meta['fondo_m'],meta['relieve_m'],True)
    salida=(w,n)
    tabla={'origen':meta,'tamano_UE':list(salida),
           'normal':'DirectX, derivadas centrales periódicas y sin desplazamiento',
           'z_minima':round(zmin,6),'z_maxima':round(zmax,6),
           'rgb8_color_sha256':guardar('T_Muro',pix,salida),'rgb8_normal_sha256':guardar('T_Muro_N',normales,salida)}
    ruta=aqui/'Muro.json'
    if '--comprobar' in sys.argv:assert json.loads(ruta.read_text(encoding='utf-8'))==tabla
    else:ruta.write_text(json.dumps(tabla,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('86 OK  Muro · paño continuo 88/3 × 44/3 m, 2048 × 1024 píxeles periódicos. '
          'Relieve 58 mm para la normal, sin cambiar la cota.')

if __name__=='__main__':
    if '--muro' in sys.argv:muro()
    elif '--enrasada' in sys.argv:preparar('Enrasada')
    else:
        for tipo in ('Caliza','Enrasada'):preparar(tipo)
        muro()
