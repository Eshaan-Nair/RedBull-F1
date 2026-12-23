. ./env.sh; for s in "$@"; do r scenes.py -- $S/f1.blend $s C:/RedBullF1/model/raw/$s.png ${PC:-100} ${SM:-320}; done
