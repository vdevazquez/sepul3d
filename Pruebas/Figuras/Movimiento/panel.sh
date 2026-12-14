#!/usr/bin/env bash
# ORDEN indica un JSON privado {"A":"/ruta/PrototipoWeb","B":"/otra/PrototipoWeb"}.
# DESTINO contiene únicamente el resultado para revisar.
set -euo pipefail
directorio="$(cd "$(dirname "$0")" && pwd)"
: "${ORDEN:?Se necesita una clave de orden}" "${DESTINO:?Falta el destino del panel}"
mkdir -p "$DESTINO"
fuente=/usr/share/fonts/truetype/dejavu
titulo="fontfile=$fuente/DejaVuSans-Bold.ttf:fontsize=23:fontcolor=0x304750"
tecla="fontfile=$fuente/DejaVuSans-Bold.ttf:fontsize=15:fontcolor=0x304750"
reloj="fontfile=$fuente/DejaVuSansMono.ttf:fontsize=15:fontcolor=0x304750"
leyenda="fontfile=$fuente/DejaVuSans-Bold.ttf:fontsize=12"
tiempo="%{eif\\:floor((n+1)/60)\\:d\\:2}.%{eif\\:mod(round((n+1)*100/60)\\,100)\\:d\\:2} s"
filtro="drawtext=$titulo:text='A':x=24:y=21,drawtext=$titulo:text='B':x=632:y=21"
for x in 0 608; do
    filtro+=",drawtext=$reloj:text='$tiempo':x=$((x+584))-tw:y=25"
    filtro+=",drawtext=$leyenda:fontcolor=0x934119:text='I':x=$((x+19)):y=649"
    filtro+=",drawtext=$leyenda:fontcolor=0x115458:text='D':x=$((x+41)):y=649"
    filtro+=",drawbox=x=$((x+523)):y=656:w=66:h=2:color=0x304750:t=fill"
    filtro+=",drawtext=$leyenda:fontcolor=0x304750:text='50 cm':x=$((x+556))-tw/2:y=638"
done
while read -r i j texto; do
    for x in 0 608; do
        filtro+=",drawtext=$tecla:text='$texto':x=$((x+69)):y=25:enable='between(n,$i,$j)'"
    done
done < <(node -e 'let i=0;for(const [n,b] of JSON.parse(require("fs").readFileSync(process.argv[1])).pasos){
 const texto=(b.includes("+")?"Mayús  +  ":"")+b.replace("+","").toUpperCase().split("").join("  +  ");
 if(texto)console.log(i,i+n-1,texto);i+=n
}' "$directorio/../../Movimiento/Trigo.json")
if [[ -n "${MUESTRA:-}" ]];then
    ffmpeg -threads 1 -filter_threads 1 -v error -y -i "$MUESTRA" -vf "$filtro" -frames:v 1 -threads 1 "$DESTINO/Muestra.png"
    exit
fi
test ! -e "$DESTINO/Comparacion.mp4"
node "$directorio/panel.mjs" --pelicula | ffmpeg -threads 1 -filter_threads 1 -v error -n \
    -f rawvideo -pix_fmt rgb24 -r 60 -s 1216x672 -i pipe:0 -vf "$filtro" -an \
    -c:v libx264 -threads 1 -pix_fmt yuv420p -crf 17 -preset veryfast -movflags +faststart "$DESTINO/Comparacion.mp4"
