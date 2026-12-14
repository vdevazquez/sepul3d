"""Prepara dos registros del mismo estudio con huellas de sus fuentes. No modifica las referencias de origen."""
from pathlib import Path
import json,hashlib,os,numpy as np
from cruce import getcam,Y,V
from fase import ordx
AQUI=Path(__file__).resolve().parent
REF=Path(os.getenv('OP',Path(__file__).resolve().parent.parent/'Frentes/Bordes/Pavimento/OpticaPuertas'))
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def quant(x):return np.round(x,6).tolist()
def candidatos():
    v=read(AQUI/'vertical_o.json')
    g=read(REF/'Geometria.json');o=read(REF/'Ajustes.json')['O']['comun']
    s0,e0,z0=o['centro'];u=v['pruebas']['comun']['0'];d=u['offset_jamba']
    p=g['poniente'];a,b=s0-p['radio'],s0+p['radio']
    z=p['z_apoyo']
    ss=np.array(u['franjas_s'])
    assert len(ss)==13 and np.min(np.diff(ss))>.1
    h=np.mean(list(u['alturas'].values()),axis=0)
    assert len(h)==4
    # Tres porciones inferiores de señal, medidas sobre zonas visibles.
    # Son testigos de lectura y permanecen en colección separada.
    c=getcam(19)
    limites=[(a,b)]
    for l,r,y in [(465.,496.,596.896),(464.,511.,601.512),(464.,511.,606.808)]:
        iz,de=c.plano(np.array([[l,y],[r,y]]),1,e0+d)[:,0]
        assert iz>a and de<b
        limites.append((iz,de))
    cotas=[.044,.028,.027,.027]
    bandas=[dict(id=k+1,s=quant([a1,b1]),traza_relativa_m=quant(h[k]),z=quant(z+h[k]),alto_provisional_m=valor,estado='testigo parcial. Fijación y extensión sin determinar' if k else 'línea superior, extremos a las jambas por comprobar')for k,((a1,b1),valor)in enumerate(zip(limites,cotas))]
    optica={}
    for nombre,e in [('A',e0+d),('B',d)]:
        ens={}
        for n in (17,19):
            cam=getcam(n);x=ordx(cam,ss,e,Y[n]);obs=V[n]
            resid=x[:len(obs)]-obs
            alt=np.c_[np.full(4,s0),np.full(4,e),h+z]
            xy=cam.proyectar(alt)
            anterior=np.array([435.736,471.65,475.379,479.488]if n==17 else[549.344,596.896,601.512,606.808])
            slope=np.array([-.012,.061,.085,.074]if n==17 else[-.005,.005,-.001,.003])
            err_y=xy[:,1]-anterior-slope*(xy[:,0]-(210 if n==17 else 478))
            ens[n]=dict(x_proyectada=quant(x),residuo_x_px=quant(resid),mediana_abs_x=quant(np.median(abs(resid))),
             punto_central_bandas_xy=quant(xy),residuo_y_px=quant(err_y),mediana_abs_y=quant(np.median(abs(err_y))))
        optica[nombre]=dict(e=round(float(e),6),fotografias=ens)
    # Además de los siete ecos retrasados se registran dos apoyos orientativos
    # del plano lateral sur. No se deduce de ellos la existencia de un herraje.
    puntos=read(REF/'../Portales.json')['poniente']['franja_retrasada']['detalle']
    apoyos=[dict(categoria='Eco de suelo'if p[3]==2 else'Eco no clasificado',sez=p[:3])for p in puntos]
    apoyos.extend([dict(categoria='Segundo retorno de fachada sur',sez=v1)for v1 in [[1.748,-.534,112.017],[1.759,-.262,112.765]]])
    apoyos.extend([dict(categoria='Contacto óptico '+k,sez=o['cruces'][k]['sez'])for k in ['N umbral','S umbral','N arco','S arco']])
    deps=[REF/'Poniente_reja.blend',REF/'Poniente_reja.json',REF/'Geometria.json',REF/'Ajustes.json',REF/'../Portales.json',AQUI/'vertical_o.json',AQUI/'escalas.json']
    return dict(titulo='El Salvador · cierre de poniente · contraste de registros',
      estado='Sin modificación de la iglesia ni de la rasante del juego. Hipótesis del plano de hierro. No acredita bisagras, herrajes ni conexión del pavimento.',
      creditos='Medidas adaptadas de las fotos 17 y 19 de Rowanwindwhistler (2012), CC BY-SA 3.0, en Commons. Adaptación CC BY-SA 4.0. Edificios INSPIRE de la Dirección General del Catastro 40227, LiDAR-PNOA-cob3 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL.',
      ejes=g['ejes']['O'],e_base=0.,e_jamba=e0,s_centro=s0,limites_s=quant([a,b]),z_apoyo=z,
      z_arranque_arco=p['z_arranque_arco'],radio=p['radio'],verticales_s=quant(ss),diametro_provisional_m=.024,
      remates=bandas,apoyos=apoyos,registros=optica,fuentes={f.name:sha(f)for f in deps},
      criterio='A mantiene la profundidad absoluta inferida de la óptica. B aplica solo la profundidad relativa a la cara anterior de la maqueta. Se prueba con la misma cantería en ambos casos.')
if __name__=='__main__':
    d=candidatos()
    p=AQUI/'Cierre_poniente.json';p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print(p,sha(p))
