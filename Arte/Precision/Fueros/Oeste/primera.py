from perfil import *
def generar():
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 from PIL import Image
 rgb=np.asarray(Image.open(A/'Referencias/IGN/PNOA_2023_07_25cm.jpg'))
 fig,axs=plt.subplots(4,1,figsize=(17,10.6),sharex=True)
 fig.subplots_adjust(top=.961,bottom=.065,hspace=.18,left=.043,right=.99)
 for ax in axs:
  ax.set_facecolor('#1e282e');ax.axhline(0,lw=.5,color='#91c4cb')
  ax.tick_params(labelsize=8)
  ax.set_xticks(np.arange(0,226,5));ax.grid(alpha=.12)
  ax.set_xlim(-2,225.)
 f=m&(r> .23)&(r<1.32)
 for row,xv,yv in [(axs[0],pk,-sep),(axs[1],pk,r)]:
  for sel,clr,siz in [(piso,'#92a9bd',1.),(pie,'#2b6674',1.8),(f,'#f09232',4.),(alto,'#f7db6e',4.)]:
   row.scatter(xv[sel],yv[sel],s=siz,c=clr)
 axs[0].set_ylim(-7.5,4);axs[1].set_ylim(-1.5,1.35)
 axs[0].set_ylabel('Normal al eje · m')
 axs[1].set_ylabel('Cota sobre eje · m')
 t=sh.line_locate_point(vial,sh.points(alineacion))
 d=sh.distance(vial,sh.points(alineacion))
 axs[0].plot(k0-t,-d,lw=.9,c='#4bc39e',ls='--')
 m0=(sep<0)&(sep>-8)&(r<23.)&(r>-.3)
 axs[2].scatter(pk[m0],r[m0],s=2.,c=np.select([c[m0]==6,c[m0]==2],['#d78e50','#a6cdd2'],default='#466678'))
 axs[2].set_ylim(-.7,21.3);axs[2].set_ylabel('Lado norte · m')
 for i in [488,489,490,491,492,493,324,291,290,289]:
  p=np.array(parts[i][1][0])
  pk0=k0-sh.line_locate_point(vial,sh.points(p))
  axs[2].plot([pk0.min(),pk0.max()],[20.5,20.5],lw=1.,color='#ebe7dd')
  axs[2].text(pk0.mean(),18.5,str(i),color='#fafafa',ha='center',fontsize=8)
 axs[3].plot(s,h,color='#ced7ba',lw=1.)
 axs[3].scatter(pk[f],z[f],c='#e0a863',s=2.)
 axs[3].set_ylim(73.3,78.5);axs[3].set_ylabel('Z local · m')
 fig.text(.043,.972,'Los Fueros hacia poniente  ·  Línea de calle sobre eje de la cartografía original y franja elevada del borde sur',fontsize=12)
 fig.text(.043,.018,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. www.jcyl.es. Ejes © OpenStreetMap contributors. Huellas DGC.')
 fig.savefig(D1/'Alineacion.png',dpi=78)
if __name__=='__main__':generar()
