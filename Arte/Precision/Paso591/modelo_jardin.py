"""Modelo opcional de la alineación bajo las copas. Blender 4.3.2. Metros."""
from pathlib import Path
import json,sys,math,random,os
D=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parents[1]/'Geometria'))
import taller as t
t.root=D
os.environ.pop('RENDER',None)
v=t.read(D/'Perfil.json')['ensayo']
s,c,luces=t.setup('Santos Justo y Pastor · hipótesis del zócalo junto al arbolado')
ref='Orientación DGC CP 40227, LiDAR PNOA 2025 y arranque modelado en Santos. Hipótesis parcial. Retorno de copa o de hierro posible. Sin verificación en campo.'
M=t.Model('Jardin_ensayo',(-12.,86.,80.),ref)
calle,trasera,z=[[t.Vector(x)for x in v[k]]for k in ('calle','interior')]+[v['z']]
R=random.Random(462591)
junta=t.col('766854'); piedra=t.col('998871'); coronacion=t.col('887965')
control=[]
for k in (0,1):
    longitud=(calle[k+1]-calle[k]).length
    def q(a,b,h):
        r=a/longitud
        ne=calle[k].lerp(calle[k+1],r)
        so=trasera[k].lerp(trasera[k+1],r)
        xy=ne.lerp(so,b/.345)
        return (*xy,(1-r)*z[k]+r*z[k+1]+h)
    def volumen(poly,y,Y,color):
        M.prism([q(a,y,h)for a,h in poly],[q(a,Y,h)for a,h in poly],color)
    def cuerpo(u,U,y,Y,h,H,color):
        volumen([(u,h),(U,h),(U,H),(u,H)],y,Y,color)
    # El límite exterior del modelo visual coincide con los polígonos de control.
    # Aparejo irregular genérico, sin presumir juntas idénticas a las del original.
    altura=2.55 if k==0 else 2.35
    cuerpo(0,longitud,.039,.323,-altura,-.102,junta)
    cuerpo(.0008,longitud-.0008,.018,.332,-.17,-.019,coronacion)
    n=round(longitud/.62)
    for i in range(n):
        a,b=longitud*i/n,longitud*(i+1)/n
        cuerpo(a+.002,b-.002,0,.345,-.162,.0,t.scale(coronacion,R.uniform(.92,1.085)))
    h=-.166
    while h>-altura+.07:
        H=h-R.uniform(.157,.258)
        if H<-altura+.10:H=-altura
        a=0
        while a<longitud-.015:
            b=a+R.uniform(.21,.535)
            if b>longitud-.08:b=longitud
            l,r=a+.004,b-.004
            low=H+.006
            high=h-.006
            def du():return min((r-l)*.19,R.uniform(.012,.049))
            def dz():return min((high-low)*.2,R.uniform(.006,.043))
            p=[(l,low+dz()),(l+du(),low),(r-du(),low),(r,low+dz()),(r,high-dz()),(r-du(),high),(l+du(),high),(l,high-dz())]
            volumen(p,R.uniform(.008,.032),.057,t.scale(piedra,R.uniform(.71,1.17)))
            a=b
        h=H
    control.append({'calle':v['calle'][k:k+2],'interior':v['interior'][k:k+2],'z_superior':z[k:k+2],'base_relativa':-altura})
t.camera(s,luces,(-10.82,86.225,81.79),(-14.8,89.725,80.525),24)
t.write(s,M,{'sobre_parte':[],'sustituye_visual':[],'origen':'EPSG:25830, metros locales E−437250 N−4572050 H−900','referencia':ref,'tramos':control,'mobiliario':'mobiliario_jardin.json','limitaciones':'Dos caras de prueba. El vuelo no separa la verja, postes y ramas ni identifica el material. Se detiene en el último pulso. El remate del extremo es solo un cierre de la malla.'})
