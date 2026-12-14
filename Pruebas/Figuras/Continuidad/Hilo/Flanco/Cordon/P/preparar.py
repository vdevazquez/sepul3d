"""Prepara el ramal alternativo en esta carpeta sin instalarlo en el juego."""
from pathlib import Path
import os,hashlib
D=Path(__file__).resolve().parent
destino=D/os.getenv('ENSAYO','A')
destino.mkdir(exist_ok=True)
s=(D/'../../../Carga/ramal.mjs').read_text()
s=s.replace('function situar(', (D/'curva.inc').read_text()+'\nfunction situar(')
s=s.replace(' let longitud=0',(D/'extraer.inc').read_text()+' let longitud=0')
s=s.replace('if(r.anclado)arco(x[i],r.hasta,r.boca,f,r.flecha)',"if(r.anclado)x[i].copy(r.forma[i>=eliminar?i+1:i])")
s=s.replace("  for(let j=0;j<N;j++){\n   const a=x[j],b=y[j]\n   r.xy", "  apoyar(r,x,piso,false)\n  for(let j=0;j<N;j++){\n   const a=x[j],b=y[j]\n   r.xy")
s=s.replace(' r.anilla.getWorldPosition(r.b)',' recogerBrazo(r,s,w,dt,activa)\n r.anilla.getWorldPosition(r.b)\n guias(r,w)')
i=s.index('  r.p.copy(r.a)')
j=s.index('  r.hasta.copy',i)
s=s[:i]+"""  const pts=forma(r,piso,dt,flecha)
  for(let i=0;i<cuerdas.length;i++)situar(cuerdas[i],pts[i],pts[i+1],r)
"""+s[j:]
s=s.replace("function preparar(s,w)",(D/'pared.inc').read_text()+"\nfunction preparar(s,w)")
s=s.replace(" const u=gesto(r,t,activa,cambia,dt)", """ if(dt===0&&r.previa){
  r.brazo.rotation.x=r.previa[0];r.brazo.rotation.z=r.previa[1];r.bajo.rotation.x=r.previa[2]
 }
 r.bajo.rotation.z=0
 const u=gesto(r,t,activa,cambia,dt)""")
p=destino/'ramal.js.txt' 
p.write_text(s)
print(hashlib.sha256(s.encode()).hexdigest())
