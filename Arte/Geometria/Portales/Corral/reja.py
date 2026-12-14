"""Apoyo de la reja derecha. Lee el suelo existente y calcula cabida en la huella del marco."""
from pathlib import Path
import numpy as np,json,hashlib,math
folder=Path(__file__).resolve().parent
g=folder.parents[1]
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
suelo=leer(g.parent/'Nube/suelo2025.json')
aristas=leer(g.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[556][1][0]
a,b,c=np.array([aristas[i]for i in (1,0,6)])
T=(c-b)/np.linalg.norm(c-b)
T0=(b-a)/np.linalg.norm(b-a)
N,N0=[t[::-1]*[1.,-1.]for t in [T,T0]]
M=(N+N0)/(1+N@N0)
u0=8.8-np.linalg.norm(b-a)
def espacio(u,v):
    """Reproduce en doble precisión el encuentro en inglete de paño.py."""
    s=u+u0
    n=M+(N-M)*np.asarray(s)[...,None]/np.linalg.norm(c-b)
    return b+T*np.asarray(s)[...,None]+n*np.asarray(v)[...,None]
def alt(p):
    i,j=305-2*p[...,1],305+2*p[...,0]
    I,J=i.astype(int),j.astype(int)
    x,y=j-J,i-I
    z=np.asarray(suelo)
    return np.where(x+y<=1,z[I,J]*(1-x-y)+z[I,J+1]*x+z[I+1,J]*y,
        z[I+1,J+1]*(x+y-1)+z[I+1,J]*(1-x)+z[I,J+1]*(1-y))
def preparar():
    i,j=np.meshgrid(np.linspace(-.668,.668,669),np.linspace(.024,.173,151))
    p=espacio(i,j)
    z=alt(p)
    puntos=np.array([p[0,0],p[0,-1],p[-1,-1],p[-1,0]])
    assert np.max(p[...,0])<17 and np.min(p[...,0])>15
    # La cota horizontal responde al máximo a lo largo de la banda del marco
    # más una reserva visual de 15 mm, redondeada hacia arriba a 5 mm.
    # No se asigna una medida de obra al labio de piedra.
    nivel=float(math.ceil((float(z.max())+.015)*200)/200)
    vis=nivel-z[-1]
    assert np.max(vis)<.06 and np.min(vis)>.012
    return dict(tramo='F0556-00-006',eje=espacio(0,0).round(7).tolist(),
          huella_xy_m=puntos.round(7).tolist(),ancho_m=1.336,saliente_max_m=.173,
          z_cierre_actual=75.29,z_dintel=77.985,muestras=z.size,
          piso_min_max_m=np.round([z.min(),z.max()],7).tolist(),nivel_m=nivel,
          banda_vista_min_max_m=np.round([vis.min(),vis.max()],7).tolist(),
          criterio='Se reserva el espacio dentro del alcance previo del hierro. El borde se coloca 15 mm sobre la máxima cota de terreno muestreada en el marco y se redondea hacia arriba a 5 mm. La profundidad es ilustrativa y la posición del elemento no equivale a una medición directa.',
          rasante_sha256=hashlib.sha256((g.parent/'Nube/suelo2025.json').read_bytes()).hexdigest(),
          limitacion='No se conoce si existe acceso. El primer eco de terreno 2025 dentro del ancho se sitúa a unos 1,13 m hacia la calle. El marco y las barras son lectura de fachada. Se conservan sin cambios el suelo y la huella de colisión.')
if __name__=='__main__':
    d=preparar()
    (folder/'Reja.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print(d)
