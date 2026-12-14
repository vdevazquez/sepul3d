"""Delimitación del remate y del suelo de calle por alineación de pulsos contiguos."""
from vista import *
from scipy.interpolate import CubicSpline, make_smoothing_spline, BSpline
from scipy.optimize import minimize
# Estos centros sirven para seleccionar ecos. Se obtienen por agrupación en X de la banda alta.
ref=np.array([[-22,-44.95,78.21],[-19,-43.83,78.30],[-15,-42.37,78.48],[-12,-41.39,78.63],[-9,-40.83,78.71],[-7,-40.93,78.73],[-5,-41.57,78.70],[-2,-43.22,78.665],[1,-44.84,78.62],[3,-46.97,78.57],[6.5,-50.95,78.46],[7.7,-52.10,78.435],[9,-52.61,78.414],[12,-53.2,78.382],[16,-54.49,78.32],[19.8,-55.25,78.31]])
yc=CubicSpline(ref[:,0],ref[:,1],bc_type='natural')
zc=CubicSpline(ref[:,0],ref[:,2],bc_type='natural')
e=(y-yc(x))/np.hypot(1,yc(x,1))
r=z-zc(x)
marco=(x>=ref[0,0])&(x<=ref[-1,0])
cima=marco&(abs(e)<.61)&(abs(r)<.105)&(c!=6)
calzada=marco&(e>0)&(e<2.25)&(r> -1.08)&(r<-.625)&(c!=6)
fondo=marco&(e<0)&(e>-2)&(r<-1.35)
if __name__=='__main__':
 for m in [cima,calzada,fondo]:
    print(np.unique(c[m],return_counts=True),stats(e[m]),stats(r[m]))
 for i in np.argsort(x):
    if marco[i]and abs(e[i])<.75 and not(cima[i]or calzada[i]or fondo[i]):
        print(*np.round([x[i],y[i],z[i],e[i],r[i],c[i]],3))
