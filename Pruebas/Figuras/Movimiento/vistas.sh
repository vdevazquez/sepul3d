#!/usr/bin/env bash
set -euo pipefail
directorio="$(cd "$(dirname "$0")" && pwd)"
fondo="fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:fontsize=16:fontcolor=0x304750"
filtro="drawbox=x=479:y=24:w=2:h=488:color=0x31434a@0.12:t=fill,drawbox=x=959:y=24:w=2:h=488:color=0x31434a@0.12:t=fill"
filtro+=",drawtext=$fondo:text='01   FRENTE':x=26:y=23,drawtext=$fondo:text='02   PERFIL':x=506:y=23,drawtext=$fondo:text='03   VISTA ALTA':x=986:y=23"
function indicarControl() {
    filtro+=",drawtext=$fondo:text='$3':x=916-tw:y=502:enable='between(n,$1,$2)'"
}
indicarControl 0 29 'REPOSO'
indicarControl 30 179 'W'
indicarControl 180 341 'MAYÚS + W'
indicarControl 342 455 'MAYÚS + S'
indicarControl 456 539 'SOLTAR'
indicarControl 540 623 'D'
indicarControl 624 713 'A'
indicarControl 714 779 'SOLTAR'
node "$directorio/vistas.mjs" | ffmpeg -threads 1 -filter_threads 1 -v error -n \
    -f rawvideo -pix_fmt rgb24 -r 60 -s 1440x540 -i pipe:0 -vf "$filtro" -an \
    -c:v libx264 -threads 1 -pix_fmt yuv420p -crf 18 -preset veryfast -movflags +faststart "${1:-Vistas.mp4}"
