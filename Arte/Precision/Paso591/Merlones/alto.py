"""Caracterización de retornos altos en la banda de Barbacana."""
from pathlib import Path
import json, numpy as np, hashlib
D=Path(__file__).resolve().parent
F=D.parents[1]/'Barbacana/Observaciones.csv'
P=D.parents[1]/'Barbacana/roturas.json'
u,w,z,c,d=np.loadtxt(F,delimiter=';',skiprows=1).T
ancha=(w>-.35)&(w<1.20)&(z>85.5)&(z<89)
estrecha=ancha&(z>87.70)&(z<88.30)
if __name__=='__main__':
 print(u.min(),u.max(),estrecha.sum(),sum(estrecha&(u<=21.5)))
 print('u,w,z,clase')
 for i in np.argsort(u):
  if ancha[i] and z[i]>86.45:print(i,*(round(k[i],3)for k in (u,w,z,c,d)))
