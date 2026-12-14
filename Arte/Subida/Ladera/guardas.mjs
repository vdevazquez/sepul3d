// Reproducción de cambios de capa con los centros libres pero la cuerda o los extremos afectados.
import {G,F,L,M,leer,dir,guardar,lotesActivos} from './banco.mjs'
import {strict as assert} from 'node:assert'
const {radioMula:rm,radioElvira:rp}=M.C
const partida=n=>leer(dir('../../../Pruebas/Mision/Partidas/'+n+'.json'))
const bases=[partida('07_Alba_publica'),partida('05_Camino_del_Trigo')]
const banco=leer(dir('Partidas.json'))
const guardas={},cuentas={}
let conflictos=0
for(const x of banco){
 const d={lab:false,s:{ramal:x.ramal},p:x.p,m:x.m,ma:x.ma}
 assert.equal(F.afectaMuretes(d),x.tras.ajuste)
 if(F.afectaMuretes(d))conflictos++
 if(G.wall(x.p,rp-.0005,false)||G.wall(x.m,rm-.0005,false))continue
 const id=x.grupo.split('/')[0],l=lotesActivos.find(l=>l.id===id)
 if(!l)continue
 const a=F.conflicto(l,d)
 if(a&&(a.p||a.m))continue
 if(G.invadido(d.p,rp)||G.invadido(d.m,rm))continue
 const nombre=id+'/'+(!a?'libre':a.cuello?(a.cordel?'cuello y ramal':'extremos'):'solo ramal')
 cuentas[nombre]=(cuentas[nombre]??0)+1
 if(guardas[nombre])continue
 const entrada={...structuredClone(bases[+x.ramal]),plano:9,lab:true,p:x.p,m:x.m,ma:x.ma,entry:-1}
 const referencia=new M.World(structuredClone(entrada))
 assert.equal(referencia.ajustePlano,!!a)
 assert.deepEqual(referencia.data.s,entrada.s)
 const alternativa=new M.World({...structuredClone(entrada),lab:false})
 assert(!alternativa.ajustePlano)
 assert.deepEqual(alternativa.data.p,entrada.p)
 assert.deepEqual(alternativa.data.m,entrada.m)
 assert.equal(alternativa.data.plano,L.PLANO)
 guardas[nombre]={entrada,tras:x.tras}
}
console.log(conflictos,cuentas)
assert('Margen/solo ramal'in guardas)
for(const l of lotesActivos)for(const categoria of ['libre','extremos'])assert(l.id+'/'+categoria in guardas)
guardar('Guardas.json',{cuentas,guardas},true)
