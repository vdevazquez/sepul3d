from fase import *
def analizar(n,f=None):
    f=f or foto(n)
    ab=((446,511),(516,651),592)if n==19 else ((200,220),(408,511),470)
    x,y,L=vertical(n,f,*ab)
    # Gradientes iniciales de la imposta.
    slope=.0265 if n==19 else .122
    X,Y=np.meshgrid(x,y)
    l=map_coordinates(L,np.array([(Y-y[0]+slope*(X-x.mean()))/.2,(X-x[0])/.125]),order=1,mode='nearest')
    h=1.6 if n==19 else .63
    z=gaussian_filter1d(l,.15*8,axis=1)-gaussian_filter1d(l,h*8,axis=1)
    return x,y,l,z
if __name__=='__main__':
 for n in [19,17]:
    x,y,l,z=analizar(n)
    print('N',n)
    for j in range(0,len(y),10):print(round(y[j]),round(np.median(l[j:j+10]),2),round(np.mean(l[j:j+10]),2),round(np.std(z[j:j+10]),2))
