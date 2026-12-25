#!/bin/bash
# telecharge un gros fichier en 8 morceaux paralleles, reprend un debut existant, verifie le SHA-256
# usage : telecharge.sh url fichier taille sha256
set -u
URL=$1; F=$2; N=$3; SHA=$4; K=8
P="$F.parts"; mkdir -p "$P"
[ -f "$F" ] && mv "$F" "$P/00"
deb=$(stat -c %s "$P/00" 2>/dev/null || echo 0)
U=$(curl -fsSIL -o /dev/null -w '%{url_effective}' "$URL") || exit 1
pas=$(( (N-deb+K-1)/K ))
for i in $(seq 1 $K); do
  a=$((deb+(i-1)*pas)); b=$((a+pas-1)); [ $b -ge $N ] && b=$((N-1)); [ $a -ge $N ] && continue
  curl -fsS --retry 5 --retry-all-errors -r $a-$b -o "$P/$(printf %02d "$i")" "$U" &
done
wait
cat "$P"/?? > "$F" && [ "$(stat -c %s "$F")" = "$N" ] || { echo "taille incorrecte"; exit 2; }
echo "$SHA  $F" | sha256sum -c && rm -r "$P"
