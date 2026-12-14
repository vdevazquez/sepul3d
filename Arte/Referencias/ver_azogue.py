"""Criba planimétrica reproducible de aristas entre Azogue y Museo.
Python 3 y NumPy. Argumento, la raíz de la base original entregada.
El ángulo mide exposición posible en planta, no píxeles de la pantalla.
"""
from pathlib import Path
import math,csv,sys,json
import numpy as np
from eje_azogue import *
def listado(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return {r['id']:r for r in csv.DictReader(f,delimiter=';')}
frentes=listado(geom/'Frentes.csv')
tramos=listado(geom/'Tramos_DGC.csv')
casco=leer(geom/'Techos/partes.json')
L=38.0;paso=.5;campo=80
offset=np.radians(np.arange(-campo/2+paso/2,campo/2,paso))
A=[];B=[];ids=[]
for ident,d in tramos.items():
    if d['parte']=='Parte_0591':continue
    a,b=np.array([[float(d['local_X'+k]),float(d['local_Y'+k])] for k in ['0','1']])
    if not ((np.maximum(a,b)>=marcas.min(axis=0)-L)&(np.minimum(a,b)<=marcas.max(axis=0)+L)).all():continue
    ids.append(ident);A.append(a);B.append(b)
for pol in [p,q]:
    for a,b in zip(pol,np.roll(pol,1,axis=0)):
        ids.append('0591 · apoyos');A.append(a);B.append(b)
A,B=np.array(A),np.array(B)
D=B-A
def cruz(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def medir(m,direccion):
    centro=ubicacion(m)
    dx,dy=direccion*(ubicacion(m+.90)-ubicacion(m-.90))
    az=math.atan2(dy,dx)+offset
    rayos=np.c_[np.cos(az),np.sin(az)]
    den=cruz(rayos[:,None,:],D)
    with np.errstate(divide='ignore',invalid='ignore'):
        t=cruz(A-centro,D)/den;u=cruz(A-centro,rayos[:,None,:])/den
    val=np.where((t>0)&(t<L)&(u>=0)&(u<=1),t,np.inf)
    j=val.argmin(axis=1);dist=val.min(axis=1)
    # La rasante interpuesta que rebasa la cota del ojo oculta la base,
    # pero puede dejar ver el piso alto. Se anotan ambos cómputos.
    test=np.arange(.25,L,.25)
    xx,yy=(centro+test[:,None,None]*rayos[None,:,:]).transpose(2,0,1)
    tapado=((piso(xx,yy)>piso(*centro)+1.65)&(test[:,None]<dist[None,:])).any(axis=0)
    return [(ids[i],d,not b) for i,d,b in zip(j,dist,tapado) if np.isfinite(d)]
datos={};estaciones={}
for nombre,posiciones in estaciones_de_paso():
    estaciones[nombre]=len(posiciones)
    for m in posiciones:
        for modo,sentido in [('ida',1),('vuelta',-1)]:
            for codigo,d,libre in medir(m,sentido):
                todo=datos.setdefault(codigo,dict(blanca_ida=0,blanca_vuelta=0,extension_ida=0,extension_vuelta=0,
                     libre_blanca=0,libre_extension=0,menor_distancia_m=L))
                todo[nombre+'_'+modo]+=1
                todo['libre_'+nombre]+=int(libre)
                todo['menor_distancia_m']=round(min(d,todo['menor_distancia_m']),3)
def nota(x):
    return x.get('blanca_ida',0)+x.get('blanca_vuelta',0),x['extension_ida']+x['extension_vuelta']
salida=[]
for k in sorted(datos,key=lambda k:nota(datos[k]),reverse=True):
    d=frentes.get(k,{})
    i=tramos.get(k,{})
    linea=int(i['parte'][-4:]) if i else 591
    salida.append({'arista':k,'via_OSM_candidata':d.get('via_candidata',''),'estado_atlas':d.get('estado','sin frente en atlas'),
         'Casco_2025':'sí' if linea in casco else 'no','ancho_m':i.get('ancho_m',''),**datos[k]})
with (raiz/'Visibilidad_azogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=salida[0],delimiter=';');w.writeheader();w.writerows(salida)
print('Metros entre primer punto y extremos de la criba',round(fin_blanca,2),round(metros[-1],2))
print('Estaciones',estaciones,'rayos por vista',len(offset),'aristas y par de apoyos',len(salida))
