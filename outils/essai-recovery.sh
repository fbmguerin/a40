#!/bin/bash
# Attend le telephone en mode download, ecrit UNIQUEMENT la partition recovery,
# puis surveille par USB si le recovery demarre.
# usage : essai-recovery.sh image.img md5 journal.log
set -u
IMG=$1; MD5=$2; LOG=$3
ICI=$(dirname "$(readlink -f "$0")")

vu() { # vu 04e8 685d : le peripherique USB est-il present ? (lecture passive)
  for d in /sys/bus/usb/devices/*/idVendor; do
    [ "$(cat "$d" 2>/dev/null)" = "$1" ] && [ "$(cat "${d%Vendor}Product" 2>/dev/null)" = "$2" ] && return 0
  done
  return 1
}

echo "$MD5  $IMG" | md5sum -c --quiet || { echo "IMAGE ABIMEE : rien n'a ete ecrit"; exit 10; }

echo "$(date +%T) attente du mode download (60 min max)"
fin=$((SECONDS+3600))
# LineageOS utilise aussi 04e8:685d : si adb repond, ce n'est pas le mode download
until vu 04e8 685d && [ -z "$(adb devices 2>/dev/null | awk 'NR>1 && NF')" ]; do
  [ $SECONDS -ge $fin ] && { echo "$(date +%T) telephone jamais vu : rien n'a ete ecrit"; exit 11; }
  sleep 1
done
echo "$(date +%T) telephone vu en mode download"
sleep 2

# premiere commande apres l'entree en mode download, sinon la session USB est perimee
"$ICI/samloader" flash -p RECOVERY "$IMG" > "$LOG" 2>&1
code=$?
echo "$(date +%T) flash termine, code $code"
tr '\r' '\n' < "$LOG" | grep -vE '^\s*$' | tail -4 | cut -c1-160
[ $code -ne 0 ] && exit 12

fin=$((SECONDS+${4:-240})); avant=""
while [ $SECONDS -lt $fin ]; do
  usb=$(lsusb | grep -E '04e8|18d1' | cut -d' ' -f6- | tr '\n' ';')
  etat=$(adb devices 2>/dev/null | awk 'NR>1 && NF {print $2; exit}')
  [ "$usb|$etat" != "$avant" ] && { echo "$(date +%T) USB: ${usb:-rien} | adb: ${etat:-rien}"; avant="$usb|$etat"; }
  if [ "$etat" = recovery ]; then
    echo "RECOVERY DEMARRE"
    adb shell 'getprop ro.twrp.version; getprop ro.product.device; uname -r; cat /proc/cmdline | tr " " "\n" | grep -E "bootmode|boot_recovery|verifiedboot|warranty|bootloader"' 2>&1 | head -20
    exit 0
  fi
  sleep 2
done
echo "$(date +%T) aucun recovery vu par USB dans le delai"
exit 13
