"""Planta de control del cambio de tono. Profundidad y cota se miden aparte."""
from contraste_lateral import *
def visualizar(p=None):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(2,1,figsize=(14.8,11),sharex=True,sharey=True)
 fig.subplots_adjust(left=.045,right=.988,top=.965,bottom=.072,hspace=.063)
 axs[0].imshow(rgb.astype(np.uint8),extent=(-225,225,-225,225))
 m=apoyo
 axs[1].scatter(x[m],y[m],s=23,c=intensidad[m],cmap='inferno',vmin=2500,vmax=10300)
 otros=(~m)&(c<6)&(z>rasante+.25)&(y>np.interp(x,L[:,0],L[:,1]))&(x<19.8)
 axs[1].scatter(x[otros],y[otros],marker='x',s=14,c='#8b9e9c',lw=.8)
 for ax in axs:
  ax.plot(*L.T,lw=1,c='#61e8bf')
  for poly,clr in [(lfp,'#60ebec'),(tp,'#70dccb')]+[(sh.Polygon(parts[i][1][0]),'#f59e61')for i in (549,550)]:
    ax.plot(*sh.get_coordinates(poly).T,c=clr,lw=.87)
  if p is not None:ax.plot(*sh.get_coordinates(p).T,c='#fffed1',lw=1.25,ls='--')
  ax.set_facecolor('#273137')
  ax.set_aspect('equal');ax.set_xlim(.5,27.);ax.set_ylim(-54.,-44.)
  ax.set_xticks(np.arange(1,27));ax.set_yticks(np.arange(-54,-43));ax.grid(alpha=.18)
  ax.tick_params(labelsize=8)
 fig.text(.05,.973,'Llegada por Los Fueros   ·   ortofoto de julio de 2023 y respuesta del firme al vuelo de septiembre de 2025')
 fig.text(.05,.028,'Obra derivada de PNOA MA 2023 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. www.jcyl.es. Huellas DGC.')
 fig.savefig(D/'Lateral.png',dpi=78)
if __name__=='__main__':visualizar()
