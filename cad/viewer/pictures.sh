#!/bin/bash
# Redraws docs/img hero, board and signal-path after docs/model.glb or docs/build-guide.html changes.
# Needs node 22+, chromium, ImageMagick and python3. apart.jpg, rear.jpg and antenna-jack.jpg are framed by hand:
#   node shoot.mjs apart 1000 1240 out.png '{"n":450,"at":[-0.95,0.42,1],"dist":1000}'
#   node shoot.mjs rear 1200 860 out.png '{"n":450,"dist":520}'
set -e; here=$(cd "$(dirname "$0")" && pwd); I=$(cd "$here/../../docs" && pwd)/img; t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; cd "$t"
run(){ timeout 170 node "$here/shoot.mjs" "$@" | grep -v ANGLE || true; }; G='radial-gradient:#f1f5f2-#bccac2'
run closed 1100 860 h1.png '{"n":450,"at":[-0.66,0.5,1],"dist":520}'
run open 1100 860 h2.png '{"n":450,"at":[-0.5,1.0,1],"dist":560}'
run board 1200 1000 h4.png '{"n":450,"dist":440}'
magick -size 1100x860 xc:white \( -size 860x150 gradient:white-black -rotate 90 \) -gravity west -composite \( -size 860x150 gradient:black-white -rotate 90 \) -gravity east -composite mask.png
for h in h1 h2; do magick $h.png \( +clone -alpha extract mask.png -compose multiply -composite \) -alpha off -compose CopyOpacity -composite $h.m.png; done
magick -size 1800x820 "$G" h1.m.png -geometry -70-15 -composite h2.m.png -geometry +780-20 -composite -quality 90 "$I/hero.jpg"
magick -size 1200x1000 "$G" h4.png -composite -gravity center -crop 960x830+0+30 +repage -quality 88 "$I/board.jpg"
run x 1120 430 arch.png "$(python3 -c 'import json,sys;print(json.dumps({"url":"file://"+sys.argv[1],"js":open(sys.argv[2]).read(),"dpr":2,"wait":2500}))' "$I/../build-guide.html" "$here/arch.js")"
magick arch.png -quality 93 "$I/signal-path.jpg"
