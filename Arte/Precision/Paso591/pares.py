from jardin import *
if __name__=='__main__':
    m=(abs(d)<=.45)&(z>=80.85)&(z<=81.19)&(s>.3)&(s<19.22)
    for i in np.argsort(s):
        if not m[i]:continue
        j=np.where(ecos[:,6]==ecos[i,6])[0]
        print(i,round(s[i],3),[','.join(str(k)for k in np.round([s[n],d[n],z[n],c[n]],3)) for n in j])
    print('high')
    m=(abs(d)<.48)&(z>82.4)&(z<83.6)&(s<18)
    for i in np.argsort(s):
        if m[i]:print(i,*np.round([s[i],d[i],z[i],c[i],ecos[i,4],ecos[i,5],ecos[i,10]],2))
    print('edge')
    cp0=np.stack([frente[0],frente[1],estacion(13.43,0)])
    for k in range(2):
        print('cp',cp0[k],cp0[k+1])
    print([(a['id'],red(sh.distance(sh.LineString(cp0),sh.Polygon(a['puntos']))))for a in firmes if sh.distance(sh.LineString(cp0),sh.Polygon(a['puntos']))<6])
