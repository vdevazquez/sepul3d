"""Construye dos módulos virtuales para Node, sin escribir en el motor."""
from pathlib import Path
import hashlib,os,difflib
D=Path(__file__).resolve().parent
nombre=os.environ.get('VARIANTE','A')
base=D/'../AN9'
salida=D/nombre
salida.mkdir(exist_ok=True)
def escribir(texto,id):
 p=salida/(id+'.js.txt')
 p.write_text(texto)
 print(p.name,hashlib.sha256(texto.encode()).hexdigest())
def buscar(id):return (base/(id+'.js.txt')).read_text()
m=buscar('motor').replace('import {cuello,hueco,admitir,','import {cuello,hueco,admitir,orientar,')
m=m.replace('d.ma=turn(d.ma,goal,dt*2.9*acompasar)','d.ma=orientar(d,goal,dt*2.9*acompasar)')
m=m.replace('if(apoyo&&!entrando)next=admitir(d,giro,next,apoyo)','if(!entrando&&(apoyo||d.s.ramal))next=admitir(d,giro,next,apoyo||cuello(d.m,giro),dt,this.solid)')
c=buscar('contactoMula').replace('import {height,','import {wallTramo,wall,clear,move,height,')
c=c[:c.index('// Resolver también')]+(D/'giro.inc').read_text()
if nombre!='A':
 c=c.replace(" return [eje(.45*c-1.12*s),radioTestera,2.18,{extremo:eje(1.11*c-1.30*s)}]", """ const grupa=[eje(-.25),.355,1.54,{extremo:eje(-Math.max(.58,.62*c+1.015*s))}]
 const flanco=[eje(-.135-1.2*s),.595,1.52,{extremo:eje(.135-1.2*s)}]
 return [eje(.45*c-1.12*s),radioTestera,2.18,{extremo:eje(1.11*c-1.30*s),grupa,flanco}]""")
 c=c.replace(" return dist(p,closest(p,v[0],v[3].extremo))-contacto",""" const g=v[3].grupa
 return Math.min(dist(p,closest(p,v[0],v[3].extremo))-contacto,
   dist(p,closest(p,g[0],g[3].extremo))-g[1]-C.radioElvira)""")
 c=c.replace(" return [v]"," return [v,v[3].grupa,v[3].flanco]")
 m=m.replace("[...estaticos,cuelloActual]","[...estaticos,cuelloActual,cuelloActual[3].grupa]")
 m=m.replace("for(const q of [perfil[0],perfil[3].extremo])","for(const q of [perfil[0],perfil[3].extremo,perfil[3].grupa[3].extremo])")
if nombre not in ('A','B'):
 c=c.replace('eje(-.25),.355','eje(-.25),.365').replace('Math.max(.58,.62*c+1.015*s)','Math.max(.61,.648*c+1.093*s)')
 c=c.replace(' const g=v[3].grupa',' const g=v[3].grupa,f=v[3].flanco')
 c=c.replace('dist(p,closest(p,g[0],g[3].extremo))-g[1]-C.radioElvira)',"""dist(p,closest(p,g[0],g[3].extremo))-g[1]-C.radioElvira,
   dist(p,closest(p,f[0],f[3].extremo))-f[1]-C.radioElvira)""")
 m=m.replace('[...estaticos,cuelloActual,cuelloActual[3].grupa]','[...estaticos,cuelloActual,cuelloActual[3].grupa,cuelloActual[3].flanco]')
escribir(m,'motor');escribir(c,'contactoMula')
