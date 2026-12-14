"""Envolvente inferior de las hojas y ramas en la resolución de mayor detalle.
Se calculan cotas de apoyo sobre los triángulos del motor. El calado no reduce la esfera de seguridad.
"""
import numpy as np,json,gzip,os
from pathlib import Path
R=Path(os.environ["LADERA_TMP"])
leer=lambda p:json.loads(p.read_bytes())
def mallas(nombre="Follaje.tmp.json",nivel=0):
    d=leer(R/nombre)
    t=np.array(d["ramas"]["xyz"])[np.array(d["ramas"]["tri"]).reshape(-1,3)]
    g=np.array(d["hoja"]["tri"]).reshape(-1,3)
    l=np.concatenate(d["niveles"][nivel]["grupos"],axis=0)
    f=l[:,g].reshape(-1,3,3)
    return f,t
def cotas(mallas,paso=.2):
  # Dividir los triángulos en piezas de diámetro acotado y conservar la cota más baja en toda celda de la caja.
  # El límite es conservador. La cámara no utiliza el calado de la textura.
  p=np.concatenate(mallas,axis=0)
  bajo=np.floor(np.min(p[:,:,:2],axis=(0,1))/paso).astype(int)
  alto=np.floor(np.max(p[:,:,:2],axis=(0,1))/paso).astype(int)+1
  c=np.full(tuple(alto-bajo),np.inf)
  p0=p
  for l in range(10):
    if len(p)==0:break
    # Cajas que solo caen en una celda no requieren división por tamaño, salvo que su proyección sea muy alta.
    a=np.floor(np.min(p[:,:,:2],axis=1)/paso).astype(int)-bajo;b=np.floor(np.max(p[:,:,:2],axis=1)/paso).astype(int)-bajo
    bajo0=np.min(p[:,:,2],axis=1);alto0=np.max(p[:,:,2],axis=1)
    aceptar=(np.max(np.ptp(p,axis=1),axis=1)<paso*.68)|np.all(a==b,axis=1)
    if aceptar.any():
      mn=a[aceptar];mx=b[aceptar];z=bajo0[aceptar]
      assert np.max(mx-mn)<=1
      for i,j in [(mn,mn),(mx,mx),(mn,mx),(mx,mn)]:
        np.minimum.at(c,(i[:,0],j[:,1]),z)
    p=p[~aceptar]
    h=p[:,[0,1,2],:];q=(p[:,[0,1,2],:]+p[:,[1,2,0],:])*.5
    p=np.concatenate([q]+[np.stack([h[:,j],q[:,j],q[:,j-1]],axis=1)for j in range(3)],axis=0)
  assert not len(p)
  base=np.floor(np.min(p0[:,:,2]))
  c=np.floor((c-base)*100);c[~np.isfinite(c)]=-1
  return dict(origen=(bajo*paso).round(5).tolist()+[base],paso=paso,c=c.astype(int).tolist())
def resumen(tabla):
  c=np.array(tabla["c"]);n=np.count_nonzero(c>=0)
  raw=json.dumps(tabla,separators=(",",":")).encode()
  print("campo",tabla["origen"],tabla["paso"],c.shape,n,len(raw),len(gzip.compress(raw)))
  return raw
if __name__=="__main__":
  a=cotas(mallas());(Path(os.environ.get("SALIDA",Path(__file__).resolve().parent))/"Techo.json").write_bytes(resumen(a))
