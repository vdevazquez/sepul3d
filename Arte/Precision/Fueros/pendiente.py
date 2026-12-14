"""Coteja la pendientes locales de todas las caras en el firme de calle, también los bordes."""
from suelo import *
def analizar(par,aux):
 f=geometrias(par);a,b,h=f.transpose(1,0,2);N1=np.cross(b-a,h-a)
 grade=np.linalg.norm(N1[:,:2],axis=1)/N1[:,2];cent=np.mean(f,axis=1)
 cp=sh.points(cent[:,:2]);dgc=sh.union_all([sh.Polygon(parts[i][1][0])for i in [548,549]])
 test=sh.contains(aux['calzada'],cp)&~sh.contains(ext,cp)&~sh.contains(dgc,cp)
 print(stats(grade[test]),'máx interior',np.max(grade[sh.contains(aux['calzada'],cp)]))
 for i in np.argsort(-grade*test):
  if grade[i]*test[i]<.3:break
  f0=f[i];print('%4.2f %4.2f %4.2f %4.2f'%(grade[i],cent[i,0],cent[i,1],sh.Point(*cent[i,:2]).distance(aux['region'].boundary)), '  '.join('%4.2f,%4.2f'%(a,b)for a,b,h in f0))
 print('distancia eje',aux['region'].distance(eje))
 k=sh.contains(aux['calzada'],cp)
 su=sh.difference(aux['calzada'],sh.union_all([dgc,ext]).buffer(.275))
 visible=(sh.area(sh.intersection(su,sh.polygons(f[:,:,:2])))>1.e-8)
 print('visible',stats(grade[visible]))
 print('peor',f[(grade*visible).argmax()])
if __name__=='__main__':analizar(*malla())
