. ./env.sh; o="$1"; shift; for s in "$@"; do r scenes.py -- $S/car.blend $s $S/s_$s.png 50 64 | grep -v Read; L="$L $S/s_$s.png"; done; r sheet.py -- $S/$o.png 2 $L
