"""Planos de contacto de elementos en saliente sobre el frente del Teatro Bretón.
Se vinculan a las secciones de modelo_teatro.py. Sin modificar la huella catastral.
"""
from pathlib import Path
import math,json,sys
site=Path(__file__).resolve().parent
def read(f):return json.loads(Path(f).read_text('utf8'))
def escribir(items,dest='mobiliario_teatro.json'):(site/dest).write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n','utf8')
def proponer(solo_papelera):
 datos=read(site.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
 q=datos[535][1][0];A,B=q[3],q[2]
 L=math.dist(A,B)
 u,v=((k-i)/L for i,k in zip(A,B))
 def loc(x,y):return [round(A[0]+x*u-y*v,4),round(A[1]+x*v+y*u,4)]
 # Contactos prismáticos de juego en metros. Se incluye el ancho del contacto superficial.
 def caja(etiqueta,ini,fin,vuelo,z):
  return dict(elemento=etiqueta,puntos=[loc(i,j) for i,j in [(ini,-vuelo),(fin,-vuelo),(fin,.001),(ini,.001)]],alto=z)
 return [solo_papelera,caja('bajante izquierda',-.073,.038,.129,4.0),caja('esquina de sillería',.009,.381,.066,4.24),caja('zócalo izquierdo',.341,1.862,.020,.49),caja('jambas, carpintería y tirador',1.792,3.639,.177,2.52),caja('zócalo derecho',3.663,L,.020,.49),caja('bajante derecha',L-.102,L+.017,.138,4.19)]
if __name__=='__main__':escribir(proponer(read(site/'mobiliario_teatro.json')[0]),sys.argv[1] if len(sys.argv)>1 else 'mobiliario_teatro.json')
