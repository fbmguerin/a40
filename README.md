# Galaxy A40 : LineageOS 24 (Android 17), sans Google

Ce qui a marché sur **un seul téléphone**, le 25 décembre 2026. ROM non officielle : à vos risques.

**Pour reprendre le projet, avec ou sans IA :** commencer par [AGENTS.md](AGENTS.md). Les détails sont dans [docs/technique.md](docs/technique.md), la suite possible (tests, Linux, Android 18) dans [docs/pistes.md](docs/pistes.md).

## Téléphone testé

| | |
|---|---|
| Modèle | **SM-A405FN** (nom de code `a40`, Exynos 7904, 4/64 Go) |
| Firmware Samsung de base | **A405FNXXU4CWC3** (Android 11, mars 2023) |
| Bootloader | déverrouillé, version 4 (`RP SWREV B:4 K:4 S:4`) |
| KG STATE | `Checking` |
| PC | Fedora 45, `samloader` 3.0.0, `adb` |

Les autres variantes (A405FM, A405S…) n'ont pas été testées.

**Vérifié :** la ROM démarre (environ 1 minute), le recovery LineageOS s'ouvre, il installe le zip d'origine par `adb sideload`, et le téléphone redémarre ensuite.
**Pas encore vérifié :** mise à jour lancée depuis le téléphone (Updater), appels, 4G, appareil photo, empreinte, GPS, NFC, autonomie.

## Fichiers

| Fichier | Rôle | Origine |
|---|---|---|
| `fichiers/TWRP_3.6.2_11_Kevios12-a40-Unofficial.img` | recovery qui démarre sur ce téléphone | [Eureka, SourceForge](https://sourceforge.net/projects/eurekaroms/files/Recoveries/A40/TWRP/) |
| `fichiers/vbmeta-vide.img` | coupe la vérification au démarrage | fabriqué par `outils/vbmeta-vide.py` |
| `fichiers/update-binary-android14` | installateur compatible avec le noyau de TWRP | tiré d'[/e/OS 4.1.1 pour a40](https://sourceforge.net/projects/eosbuildsronnz98/files/) |

À télécharger soi-même :

- **LineageOS** : [lineage-24.0-20261013-UNOFFICIAL-a40.zip](https://github.com/Exynos7885-aosp/ota/releases/tag/a40-20261013-211715)
  SHA-256 `a85de6b63f9085fa584cd53f2a98ce923aafdad7945a5e118e204a44876bc98c`
- **samloader** : [topjohnwu/samloader-rs](https://github.com/topjohnwu/samloader-rs) (il télécharge aussi le firmware Samsung)

## Touches

| Pour | Faire |
|---|---|
| Mode download | téléphone éteint, tenir **les deux volumes** et brancher le câble, puis appui bref sur **Volume haut** |
| Recovery | téléphone éteint, tenir **Volume haut + Power** jusqu'au logo |
| Forcer l'arrêt | tenir **Volume bas + Power** environ 7 secondes |

## Installation (chemin testé)

**Efface tout le téléphone.** Bootloader déjà déverrouillé, `KG STATE : Checking` affiché en mode download.

1. En mode download, écrire le vbmeta et TWRP (faits ici en deux fois) :
   ```
   samloader flash -p VBMETA fichiers/vbmeta-vide.img --no-reboot
   samloader flash -p RECOVERY fichiers/TWRP_3.6.2_11_Kevios12-a40-Unofficial.img --no-reboot
   ```
   Remettre le téléphone en mode download entre les deux, puis démarrer directement en recovery.
2. Dans TWRP, sauvegarder l'IMEI et le réseau sur le PC. **Ne jamais publier ces fichiers.**
   ```
   for p in efs sec_efs cpefs persistent steady param; do
     adb exec-out "cat /dev/block/by-name/$p" > $p.img
   done
   ```
3. Dans TWRP : **Wipe → Format Data**, taper `yes`.
4. Corriger le zip (voir « erreur 6 » plus bas), puis l'installer :
   ```
   python3 outils/corrige-zip.py lineage-24.0-20261013-UNOFFICIAL-a40.zip fichiers/update-binary-android14 corrige.zip
   adb push corrige.zip /tmp/rom.zip
   adb shell twrp install /tmp/rom.zip
   ```
5. **Reboot → System**.
6. Une fois LineageOS démarré, remplacer TWRP par le recovery LineageOS (`recovery.img`, dans le zip de la ROM), pour que les mises à jour passent :
   ```
   unzip lineage-24.0-20261013-UNOFFICIAL-a40.zip recovery.img
   samloader flash -p RECOVERY recovery.img
   ```

**Chemin plus court, sans doute possible mais non testé :** écrire directement le recovery LineageOS à l'étape 1, puis y formater les données et envoyer le zip d'origine avec `adb sideload`. TWRP et la correction du zip deviennent alors inutiles.

## Pièges

- **Ne jamais désactiver « Déverrouillage OEM » ni reverrouiller le bootloader.** Il refuserait de démarrer LineageOS.
- **`KG STATE : Prenormal`** : tout fichier non officiel est refusé (« only official binaries are allowed »). Ici, l'état est passé à `Checking` quelques heures plus tard, après une réinitialisation, « Déverrouillage OEM » activé et un démarrage sous One UI. La cause exacte n'est pas connue.
- **Boucle de démarrage sans fin** : le bootloader mémorise le mode recovery et y retourne à chaque démarrage. Un recovery qui plante fait donc boucler le téléphone, même si Android est intact. Solution : mode download, puis un autre recovery.
- **Recoveries qui bouclent sur ce téléphone** : TWRP officiel 3.7.0_9-0 et recovery d'/e/OS 4.1.1.
- **Réinstaller le firmware Samsung sans son recovery** ne répare pas la boucle : ce firmware demande lui-même un passage en recovery.
- **« Updater process ended with signal: 6 »** (erreur 6) : l'installateur d'Android 17 a besoin de `MADV_WIPEONFORK`, absent du noyau de TWRP. Rien n'est écrit. `outils/corrige-zip.py` remplace seulement l'installateur. TWRP 3.6.1, OrangeFox R11.1 et PBRP 3.1.0 ont le même noyau que TWRP 3.6.2, donc sans doute le même problème.
- **Données non chiffrées** : avec le téléphone et un câble, quelqu'un peut lire les fichiers sans le code. Même chose avec /e/OS 4.1.1.
- **Bootloader version 4 irréversible** : impossible de revenir à un firmware Samsung plus ancien.
- **« Transfer timed out »** : la session USB est périmée. Quitter le mode download, y revenir, et lancer le flash en première commande.
- **Même identifiant USB** (`04e8:685d`) en mode download et sous LineageOS : ne pas s'y fier pour savoir où en est le téléphone.
- **Applis 32 bits** : la ROM est 64 bits uniquement.

## Outils

| Script | Rôle |
|---|---|
| `outils/corrige-zip.py` | remplace l'installateur d'une ROM, contrôle que rien d'autre ne change |
| `outils/controle-rom.py` | prépare un script qui relit les partitions du téléphone et les compare à la ROM (module Python `brotli`) |
| `outils/essai-recovery.sh` | écrit un recovery et surveille s'il démarre (attend `samloader` dans `outils/`) |
| `outils/vbmeta-vide.py` | fabrique `vbmeta-vide.img` |
| `outils/infos-recovery.py` | avant d'écrire un recovery, vérifie s'il a le même noyau que BOOT |
| `outils/analyse-rom.py` | lit une ROM sans l'installer : chiffrement, version, traces de Google (`brotli`) |
| `outils/extrait-partition.py` | reconstruit l'image `vendor` ou `system` d'une ROM (`brotli`) |
| `outils/infos-pit.py` | liste les partitions d'un fichier PIT Samsung |
| `outils/infos-boot.py`, `infos-dtbo.py`, `ramdisk.py`, `compare-fdt.py` | inspectent les images boot, dtbo et recovery |
| `outils/telecharge.sh`, `zip-distant.py`, `unlz4.py`, `surveille-usb.sh` | utilitaires : gros téléchargements, extraction, suivi USB |

Après installation, `controle-rom.py` signale `system` comme différent : c'est normal, l'installation modifie la date de montage dans l'en-tête de cette partition.

## Licence

Scripts et documentation : [MIT](LICENSE). L'image TWRP et `update-binary-android14` viennent d'autres projets et gardent leurs propres licences.

## Merci à

[Gabriel2392](https://github.com/Gabriel2392) (LineageOS 24, [discussion XDA](https://xdaforums.com/t/rom-unofficial-lineageos-24-0-cp2a-a40.4803069/)), Kevios12 et l'équipe Eureka (TWRP), ronnz98 (/e/OS), topjohnwu (samloader), LineageOS.
