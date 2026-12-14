"""Lectura numérica de las fotos de Pelayo2 y Wamba Wambez. Sin publicar los píxeles."""
from base_recta import *
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
from scipy.signal import find_peaks
FUENTES={
  'F30':dict(autor='Pelayo2',fecha='2002-08-21',ficha='https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg',
       url='https://upload.wikimedia.org/wikipedia/commons/3/3f/SepIglSalvador_21.8.2002.jpg',dimension=[1024,1536],
       sha256='307782a768b726a2547c6e72923147c252057326ee0160f4813fe96e25bdcd12'),
  'F4':dict(autor='Wamba Wambez',fecha='2010-07-24',ficha='https://commons.wikimedia.org/wiki/File:IGLESIA_DE_SAN_SALVADOR_-_panoramio.jpg',
       url='https://upload.wikimedia.org/wikipedia/commons/3/3a/IGLESIA_DE_SAN_SALVADOR_-_panoramio.jpg',dimension=[4288,2848],
       sha256='96229879534d6f2fa37889529ad375cad7d26cfa7e788befb47e2c5e3cc5278e')}
for f in FUENTES.values():f['licencia']='https://creativecommons.org/licenses/by-sa/3.0/'
def abrir(tipo):
    f=Path(os.environ['FOTO'+tipo[1:]+'_ORIGINAL'])
    assert sha(f)==FUENTES[tipo]['sha256']
    with Image.open(f)as img:
        assert list(img.size)==FUENTES[tipo]['dimension']
        return np.array(img.convert('L'),dtype=float)
k4=4288/960
k30=1
def extract(M,k,x,y,slope,ww=10,H=4,sig=-1,S=.40,step=.10):
  # x,y en coordenadas 960 de la toma próxima o 1024 de la lejana
  x0=int(np.ceil(k*(x+.5-ww)-.5));x1=int(np.floor(k*(x+.5+ww)-.5))
  ys=np.arange(y-H,y+H+step,step)
  X=np.arange(x0,x1+1)
  Y=k*(ys[:,None]+.5)-.5+(X+.5-k*(x+.5))*slope
  B=map_coordinates(M,[Y,np.broadcast_to(X,Y.shape)],order=1,mode='nearest')
  prof=np.median(B,axis=1)
  if sig!=0:q=sig*gaussian_filter1d(prof,S/step,order=1)/step
  else:q=gaussian_filter1d(prof,S/step)
  idx=np.argmax(q)
  if idx<1 or idx>=len(ys)-1:return np.nan,0,0
  a,b,c=q[idx-1:idx+2]
  return ys[idx]+step*.5*(a-c)/(a+c-2*b),b,np.ptp(prof)
def lin(x,y,deg=1):
 t=x/100
 w=np.linspace(1.,.1,len(y))
 v=np.isfinite(y)
 A=np.vander(t,deg+1,increasing=True)
 u=np.linalg.lstsq(A[v],y[v],rcond=1e-8)[0]
 return least_squares(lambda z:(A[v]@z-y[v]),u,loss='soft_l1',f_scale=.3).x
def poly(coef,x):return np.polynomial.polynomial.polyval((x)/100,coef)
X30=np.arange(82,361,12)
Y30=np.array([783.7,792.5,801.4,810.4,819.5,828.7,838.,847.7,857.7,867.4,878.6,888.8])
X4=np.arange(330,951,15)
# first three lines + partial fourth
y4=np.array([[527.6,-2.85,-.44],[561.,-3.26,-.33],[599.,-4.1,-.38],[643.7,-5.65,-.42]])
def pelayo(imp=False):
 out=[]
 for j,Y in enumerate(Y30):
   x0,x1=(82,358)if j<=4 else (82,[322,299,285,282,276,260,197][j-5])
   x=X30[(X30>=x0)&(X30<=x1)]
   y=Y-.035*(x-210)
   q,stren,delta=np.array([extract(M30,k30,x1,y1,-.035,ww=6,H=3.35,sig=-1 if j!=0 else 1,S=.52)for x1,y1 in zip(x,y)]).T
   v=np.isfinite(q)&(stren>=6.5)
   t=lin(x[v]-210,q[v]);dif=q-poly(t,x-210)
   sel=v&(abs(dif)<1.20)
   t=lin(x[sel]-210,q[sel]);dif=q-poly(t,x-210)
   if imp:print(j,len(x),sum(sel),t.round(3),np.around(np.median(abs(dif[sel])),3),dif.round(1),stren.round().astype(int))
   out.append((x,q,stren,delta,sel,t))
 return out
def wamba(imp=False,sig=0):
 out=[]
 for j,a in enumerate(y4):
   x=X4[(X4>=325)&(X4<=947)]
   if j==3:x=x[x>764]
   y=poly(a,x-620)
   slope=(a[1]+2*a[2]*(x-620)/100)/100
   q,stren,delta=np.array([extract(M4,k4,x1,y1,m,ww=7.5,H=6.7,sig=sig,S=.44)for x1,y1,m in zip(x,y,slope)]).T
   v=np.isfinite(q)&(stren>195 if not sig else stren>16)&(delta>20)
   t=lin(x[v]-620,q[v],2);dif=q-poly(t,x-620)
   sel=v&(abs(dif)<1.35)
   t=lin(x[sel]-620,q[sel],2);dif=q-poly(t,x-620)
   if imp:print(j,len(x),sum(sel),t.round(3),np.around(np.median(abs(dif[sel])),3),dif.round(1),stren.round().astype(int))
   out.append((x,q,stren,delta,sel,t))
 return out
def libre(primero,fin,pendiente=-.035,sigma=.48):
 X=np.arange(primero,fin,1.)
 Y=np.arange(785.,873.,.1)
 B=map_coordinates(M30,[Y[:,None]+(X-210)*pendiente,np.broadcast_to(X,(len(Y),len(X)))],order=1)
 L=np.median(B,axis=1)
 G=-gaussian_filter1d(L,sigma/.1,order=1)/.1
 peaks=find_peaks(G,prominence=6.,height=5.,distance=40)[0]
 return Y[peaks],G[peaks]
def resumen(filas,base):
 out=[]
 for x,y,g,h,v,t in filas:
    z=poly(t,x-base)
    good=np.isfinite(y)
    e=abs(y-z)
    out.append(dict(n=len(x),estimadas=cta(good),aceptadas=cta(v),polinomio=red(t,6),error_px=red(np.median(e[v]),4),
      error_global_px=cuant(e[good]),lecturas=red(np.c_[x[good],y[good],g[good],h[good],v[good].astype(int)],4)))
 return out
def secuencia(rectas):
    # La serie de nueve trazos negativos es el control. Los otros se dejan fuera del ajuste.
    y=np.array([v[5][0]for v in rectas]);indices=np.arange(len(y))
    def pasar(z):return z[0]+z[1]*indices/(1.-z[2]*indices)
    fit=least_squares(lambda z:pasar(z)[1:10]-y[1:10],[784.,8.5,.008])
    v=pasar(fit.x)
    return dict(modelo='a + b i / (1 − c i). Supuesto de repetición de cantos rectos equidistantes. Se ajustan los índices 1 a 9, sin imponer que los tres restantes sean peldaños.',
      parametros=red(fit.x,8),residuo_px=red(y-v,4),estimacion_px=red(v,4),intervalos_px=red(np.diff(y),4))
def principal():
 global M30,M4
 M30=abrir('F30');M4=abrir('F4')
 prueba=[]
 for l,r in [(90,273),(90,175),(132,214),(174,272),(200,266),(240,276)]:
    for m in [-.025,-.035,-.045]:
        ys,g=libre(l,r,m)
        prueba.append(dict(x=[l,r],pendiente=m,y=red(ys,2),amplitud=red(g,2)))
 lejos=pelayo();cerca=wamba()
 estudio=dict(fuentes=FUENTES,
        licencia='Observaciones, perfiles y localización de cantos sobre las fuentes citadas. Estudio SEPÚLVEDA — EL PESO DEL AGUA. Adaptación CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/. Sin incorporar las imágenes a las mallas ni texturas.',
        columnas='Polinomio en potencias crecientes de (x−base)/100. Lecturas por banda en x, y, amplitud del filtro, diferencia local de brillo y selección final 0 o 1. Píxel cero en el primer centro. En F4 se expresan píxeles equivalentes de una imagen de 960 px de ancho. Las mediciones se hacen sobre el original, sin alterar los archivos.',
        F30=dict(base=210,ancho=1024,metodo='Barrido exploratorio de picos negativos de gradiente entre y 785 y 873, separación ≥4 px. Dieciocho combinaciones de banda y pendiente. Después se ajustan doce trazos locales, el primero con gradiente positivo y los once restantes con gradiente negativo. Paso numérico 0,1 px. El intervalo no equivale a resolución óptica.',
          exploracion=prueba,filas=resumen(lejos,210.),serie=secuencia(lejos)),
        F4=dict(base=620,ancho=960,metodo='Cuatro cantos próximos. Máximos de claridad locales sobre la imagen original de 4288 px. La cuarta arista solo entra en la zona derecha. La lente curva las aristas en la imagen.',
          filas=resumen(cerca,620.)))
 escribir('Trazos.json',estudio)
 print('F30',[(q['aceptadas'],q['polinomio'],q['error_px'])for q in estudio['F30']['filas']])
 print('Secuencia',estudio['F30']['serie'])
 print('F4',[(q['aceptadas'],q['polinomio'],q['error_px'])for q in estudio['F4']['filas']])
if __name__=='__main__':principal()
