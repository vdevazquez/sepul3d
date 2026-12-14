#!/usr/bin/env bash
set -euo pipefail
directorio="$(cd "$(dirname "$0")" && pwd)"
fondo="fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:fontsize=16:fontcolor=0x304750"
filtro="drawbox=x=479:y=24:w=2:h=488:color=0x31434a@0.12:t=fill,drawtext=$fondo:text='A   ANTERIOR':x=26:y=23,drawtext=$fondo:text='B   PROPUESTA':x=506:y=23"
node "$directorio/pelicula.mjs" | ffmpeg -threads 1 -filter_threads 1 -v error -n \
    -f rawvideo -pix_fmt rgb24 -r 60 -s 960x540 -i pipe:0 -vf "$filtro" -an \
    -c:v libx264 -threads 1 -pix_fmt yuv420p -crf 18 -preset veryfast -movflags +faststart "${1:-Comparativa.mp4}"
