"""Contactos auxiliares de la acera, en E,N local. La puerta del 6
se retranquea únicamente a la altura de paso. No cambia la huella DGC.
"""
from alfonso import *
def preparar():
    obra=leer(fuera/'Obra.json')
    m=leer(fuera/'Casas.json')
    q=xy(m['cuerpos']['Seis']['perfil_uv']).round(6)
    pol=Polygon(q);extra=pol.difference(huella(787))
    assert extra.area<.00003
    L=[]
    def contorno(nombre,q,z):
        L.append(dict(nombre=nombre,puntos=xy(q).round(6).tolist(),z=round(z,5)))
    for i,per in enumerate(obra['pretiles']):
        if i in (5,6):continue
        for a,b in zip(per,per[1:]):
            x=np.array(a[:2]);y=np.array(b[:2]);e=y-x
            n=e[::-1]*[-1,1]/np.linalg.norm(e)/2
            contorno('Peto'+str(i),[x+n*a[4],y+n*b[4],y-n*b[4],x-n*a[4]],max(a[3],b[3]))
    for j in [53.545,15.316,53.42]:
        y,r,h={53.545:(-28.22,.136,80.34),15.316:(-26.632,.723,71.9),53.42:(-25.55,.209,74.18)}[j]
        ang=np.arange(12)*np.pi/6.
        contorno({53.545:'Poste',15.316:'Vidrio',53.42:'Papelera'}[j],np.stack((j+r*np.cos(ang),y+r*np.sin(ang)),1),h)
    t=obra['paso']
    for signo in [-1,1]:
        a=t['u']+signo*(t['ancho']*.5-.024)
        contorno('Baranda'+str(signo),[[a-.033,-25.091],[a+.033,-25.091],[a+.033,-27.732],[a-.033,-27.732]],74.16)
    escribir(fuera/'Paso.json',dict(limite=q.tolist(),id=787,cierres=L,escalera=t,
         nota='La baranda ante el acceso se cierra también a la cota baja del patio, con altura insuficiente en el arranque para un recorrido bajo el tablero.'))
    print('Contacto',len(L),'tramos de mobiliario',len(q),'vértices en fachada',round(huella(787).area-pol.area,3),'m² de retranqueo')
if __name__=='__main__':preparar()
