from barrotes import *
V={17:np.array([201.125,203.125,205.25,207.375,210.25,212.375,214.,217.,219.125]),19:np.array([445.5,451.125,456.,461.625,468.,473.125,479.375,484.25,489.25,494.5,499.75,504.875,512.625])}
Y={17:470,19:592}
def lineas(n,ajuste):
    c=getcam(n,ajuste);x=V[n]
    r=c.rayos(np.c_[x,np.full_like(x,Y[n])])
    t=r[:,0]/r[:,1]
    return c.o[0]-c.o[1]*t,t
def cruce(v,offset=0):
    a,b=lineas(17,v)
    x,y=lineas(19,v)
    x=x[offset:offset+len(a)];y=y[offset:offset+len(a)]
    e=(x-a)/(b-y);s=a+b*e
    return s,e
if __name__=='__main__':
 for i in range(4):
    s,e=cruce('comun',i);print(i,s.round(3),e.round(3),'std',e.std().round(4))
 print('centro',A['comun']['centro'])
 d=np.array([cruce(v)[1]-a['centro'][1]for v,a in A.items()]);print('relativa',np.median(d,axis=1).round(3));print(np.round(np.median(d,axis=0),3))
 a,b=lineas(19,'comun')
 print('barras frontales',np.round(a+b*(-.48),3),np.diff(a+b*(-.48)).round(3))
