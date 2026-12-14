"""Lectura de máximos de derivada en copias originales de Commons proporcionadas localmente.
No descarga ni modifica imágenes. Los resultados son coordenadas en píxeles y estadísticos.
"""
from pathlib import Path
from PIL import Image
import hashlib,json,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as g
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parent
# Cada línea es una hipótesis de borde localizado en el mínimo de derivada del brillo
# salvo la llegada a la losa y el pie donde la derivada es positiva.
L={25:[[0,654,110,375,1,-.018],[1,643.5,110,374,-1,.005],[2,630.7,117,369,-1,.025],[3,619.8,135,359,-1,.026],[4,609.,153,324,-1,.033],[5,599.6,169,310,-1,.051],[6,589.3,180,300,1,.055],[7,586.,180,299,1,.055]],
   28:[[0,619.1,247,357,1,.019],[1,611.3,244,350,-1,.031],[2,603.,244,345,-1,.043],[3,595.6,244,338,-1,.047],[4,588.,244,308,-1,.059],[5,581.7,244,300,-1,.068],[6,574.2,244,291,1,.07],[7,572.3,246,290,1,.068]],
   41:[[1,533.7,142,365,-1,.017],[2,523.4,145,358,-1,.030],[3,514.2,145,351,-1,.033],[4,505.,164,320,-1,.047],[5,496.8,180,306,-1,.060],[6,487.73,187,292,1,.058]]}
def analizar(j,archivo):
 R=4.8 if j==41 else 3.8
 v0=340 if j==41 else 520
 with Image.open(archivo) as im:
  assert im.width==round(R*960) and im.height==round(R*(v0+200))
  A=np.asarray(im)[-round(200*R):,:round(420*R),:3].mean(axis=2,dtype=np.float32)
 Gy=g(A,.30*R,order=1,axis=0)
 Gy=g(Gy,.60*R,order=0,axis=1)
 ans={}
 for num,v,x0,x1,sg,slope in L[j]:
  cols=np.arange(int(x0*R),int(x1*R),3)
  x=(cols+.5)/R
  y=np.arange(-8,9)[:,None]+np.rint((v+(x-240)*slope-v0)*R-.5).astype(int)
  m=Gy[y,cols]*sg
  if num in [6,7] and j in [25,28]:m[abs(np.arange(17)-8)>4,:]=-1
  ii=m.argmax(0);depth=m.max(0)
  z=v0+(np.take_along_axis(y,ii[None,:],axis=0)[0]+.5)/R
  sel=(abs(ii-8)<(4 if num in [6,7] and j in [25,28] else 8))&(depth>1.1)
  X=np.column_stack([np.ones(sel.sum()),x[sel]-240.])
  b=least_squares(lambda p:X@p-z[sel],[v,slope],f_scale=.19,loss='soft_l1').x
  r=abs(X@b-z[sel]); print(j,num,'%.2f %+.4f'%(b[0],b[1]),len(r),'q50 %.2f'%np.median(r))
  ans[num]=dict(x=[x0,x1],ordenada_x240=round(b[0],6),pendiente=round(b[1],8),signo=sg,perfiles=len(r),mediana_error_px=round(float(np.median(r)),5))
 return ans
if __name__=='__main__':
 carpeta=Path(sys.argv[1])
 tomas={}
 for j in [25,28,41]:
  archivo=carpeta/f'{j}_url.jpg'
  tomas[j]={'sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'lineas':analizar(j,archivo)}
 if '--guardar' in sys.argv:(ROOT/'Lectura.json').write_text(json.dumps(tomas,indent=1)+'\n')
