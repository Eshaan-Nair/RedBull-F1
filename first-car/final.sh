. ./env.sh; for s in "$@"; do r scenes.py -- $S/car.blend $s C:/RedBullF1/first-car/raw/$s.png 100 384 | grep -v Read; echo $s $(date +%T); done
