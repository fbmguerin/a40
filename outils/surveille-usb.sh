#!/bin/bash
# note chaque changement USB du telephone ; usage : surveille-usb.sh secondes
fin=$((SECONDS+${1:-90})); avant=x
while [ $SECONDS -lt $fin ]; do
  u=$(lsusb | grep -E '04e8|18d1' | cut -d' ' -f6- | tr '\n' ';'); a=$(adb devices 2>/dev/null | awk 'NR>1 && NF {print $2; exit}')
  [ "$u|$a" != "$avant" ] && { echo "$(date +%T) USB: ${u:-rien} | adb: ${a:-rien}"; avant="$u|$a"; }
  sleep 1
done
