"""Puntos de dirección DGC AD 40227. No extrae ni guarda referencias de parcelas."""
from datos import *
import re,zipfile
def tabla_local(fichero):
    with zipfile.ZipFile(fichero)as a:
        name=next(p for p in a.namelist()if p.lower().endswith('.gml'))
        src=a.read(name).decode('latin1')
    calles=dict(re.findall(r'<AD:ThoroughfareName gml:id="ES.SDGC.TN.40.227.(.*?)">.*?<GN:text> (.*?)<',src,re.S))
    out=[]
    for v,n,e,r in re.findall(r'<AD:Address gml:id="ES.SDGC.AD.40.227.(\d+)\.([^.]+)\.[^"]+">.*?<gml:pos>([^ ]+) ([^<]+)<',src,re.S):
        x,y=float(e)-437250,float(r)-4572050
        q=sh.Point(x,y)
        dist,i=min((q.distance(p),k) for k,p in huellas.items())
        if 'FUEROS' in calles[v] or dist<.85:
            out.append([calles[v],n,round(x,3),round(y,3),i if dist<2 else '',round(dist,3) if dist<2 else '',round(q.distance(vial),3)])
    return out
if __name__=='__main__':
    fich=Path(sys.argv[1])
    for q in tabla_local(fich):print(q)
