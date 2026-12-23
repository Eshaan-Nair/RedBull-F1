U="file:///C:/RedBullF1/model/tex/livery.html"; W=C:/RedBullF1/model/tex
for s in L R; do for k in body tub plate; do sh shot.sh "$U?k=$k&s=$s" "$(cygpath -w $PWD/tex/$k$s.png)" 4096 831 2; done; done
sh shot.sh "$U?k=tyre" "$(cygpath -w $PWD/tex/tyre.png)" 1024 1024 2; sh shot.sh "$U?k=rauch" "$(cygpath -w $PWD/tex/rauch.png)" 800 320
