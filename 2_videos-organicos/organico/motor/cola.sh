#!/bin/bash
# Varios videos en fila, uno a la vez. Uso: bash cola.sh previa|final <id> <id>…
# Si Chrome se cuelga (código 9) repite; el video final sigue desde el último trozo.
export PYTHONUTF8=1; cd "$(dirname "$0")"
modo=$1; shift; [ "$modo" = previa ] && op="--hoja 12" || op=""
for v in "$@"; do
  for intento in 1 2 3 4 5 6 7 8; do python hacer.py "$v" $op > "salida/$v/$modo.log" 2>&1; c=$?; [ $c = 9 ] || break; done
  echo "$(date +%H:%M) $v codigo $c intento $intento: $(grep -v 'memoria baja' "salida/$v/$modo.log" | tail -1 | cut -c1-300)"
done
