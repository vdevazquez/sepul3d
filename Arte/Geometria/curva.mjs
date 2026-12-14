// Se ejecuta al recortar los paños gráficos desde CPython. Lee pares XY en metros.
import {readFileSync} from 'node:fs'
import {proyectorBanda} from '../Precision/Fueros/banda.js'
const {puntos,eje,periodo,origen_uv:[ox,oy]}=JSON.parse(readFileSync(0,'utf8'))
const uv=proyectorBanda(eje)
process.stdout.write(JSON.stringify(puntos.map(([x,y])=>{
 const [s,d]=uv(x,y)
 return [(s+ox)/periodo,(-d+oy)/periodo]
})))
