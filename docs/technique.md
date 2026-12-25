# Fiche technique

D'où vient chaque information : **testé** = constaté sur le téléphone, **lu** = trouvé dans un fichier ou dans du code, **rapporté** = écrit par quelqu'un d'autre.

## Partitions

Lu dans le PIT du firmware A405FNXXU4CWC3 avec `outils/infos-pit.py`. Les tailles du PIT sont en blocs de **512 octets**, pas 4096. Le numéro est aussi celui de `/dev/block/mmcblk0pN` (confirmé par TWRP).

| N° | Nom | Taille | Contenu actuel |
|---|---|---|---|
| 3, 4, 5 | EFS, SEC_EFS, CPEFS | 20, 20, 8 Mo | IMEI et réseau : ne jamais écrire |
| 12 | PARAM | 8 Mo | réglages du bootloader, dont `REBOOT_MODE` |
| 15 | BOOT | 36 Mo | LineageOS |
| 16 | RECOVERY | 53 Mo | recovery LineageOS |
| 17, 18 | DTB, DTBO | 8, 8 Mo | LineageOS |
| 19 | RADIO | 45 Mo | modem Samsung CWC3 |
| 22 | VBMETA | 0,5 Mo | vbmeta vide, flags 3 |
| 25 | SYSTEM | 4920 Mo | LineageOS, exactement la taille de la ROM |
| 26 | VENDOR | 656 Mo | LineageOS |
| 27 | PRODUCT | 496 Mo | firmware Samsung, non écrit par LineageOS |
| 28 | CACHE | 400 Mo | formatée |
| 32 | USERDATA | le reste | données, non chiffrées |

Le téléphone est « A-only » : un seul jeu de partitions, avec un vrai recovery. Aucun repartitionnement n'est nécessaire.

## Démarrage

Le bootloader Samsung (S-Boot, signé, non remplaçable) lance le noyau de BOOT ou de RECOVERY.

**`REBOOT_MODE`** (lu dans `sboot.bin`, puis testé) : S-Boot mémorise le mode de démarrage dans PARAM.

- 4 = recovery, 0 = normal.
- Il passe à 4 avec Volume haut + Power, ou quand on écrit CACHE, contenue dans les fichiers CSC **et** HOME_CSC de Samsung.
- Il ne revient à 0 que lorsqu'un noyau redémarre proprement.
- Donc un recovery qui plante boucle sans fin, et Android n'est jamais essayé. Avec un recovery sain, le téléphone s'y ouvre tout seul, sans aucune touche : c'est comme ça que la cause a été confirmée.

Le [portage Gentoo](https://github.com/qcom-toolbox/a40-gentoo) en tient compte : son noyau 4.4 efface ce mode lors d'un redémarrage simple (`kernel/a40-local-changes.patch`).

**À faire avant d'essayer un nouveau BOOT :** redémarrer une fois normalement, pour repartir d'un `REBOOT_MODE` à 0. Sinon, impossible de savoir qui plante, BOOT ou RECOVERY.

**Messages normaux avec un bootloader déverrouillé :** l'avertissement rouge sur l'intégrité du logiciel, puis « press power key to continue ».

## Reconnaître le mode par USB

Testé avec `lsusb` et `adb devices`.

| Mode | USB | `adb devices` |
|---|---|---|
| Download | `04e8:685d` | rien |
| LineageOS | `04e8:6860`, puis `04e8:685d` | `device` |
| TWRP 3.6.2 | `04e8:6860` | `recovery` |
| Recovery LineageOS, en attente d'un zip | `18d1:d001` | `sideload` |

Juste après l'installation de LineageOS, `adb` affiche `device` mais refuse tout (`error: closed`). Sans doute le mode limité d'Android pendant la configuration initiale.

## Recoveries

| Recovery | Noyau | Résultat | SHA-256 (début) |
|---|---|---|---|
| LineageOS 24, `recovery.img` dans le zip de la ROM | identique à celui de BOOT | **marche** | `4a07e62cafeb9675` |
| [TWRP 3.6.2_11](https://sourceforge.net/projects/eurekaroms/files/Recoveries/A40/TWRP/) (Kevios12) | 4.4.288 Eureka R8.0.1 | **marche**, sauf installateurs Android 17 | `51eb39ce9478ceef` |
| TWRP 3.7.0_9-0 officiel | 4.4.177 | plante et boucle | `8869ad39bcb22b57` |
| /e/OS 4.1.1 | 4.4.302-p6, en-tête v0 sans dtbo | plante et boucle | `c5bfeaed319b514f` |
| TWRP 3.6.1_11 (Eureka) | le même que TWRP 3.6.2 | non essayé | `df4579351866b92d` |
| OrangeFox R11.1 | le même que TWRP 3.6.2 | non essayé | `57e1410e8c15bfb1` (zip) |
| PBRP 3.1.0 | le même que TWRP 3.6.2 | non essayé | `51e5ad8a34e67fc8` (zip) |

Avant d'écrire un recovery, `outils/infos-recovery.py` vérifie s'il a le même noyau que le BOOT qui tourne déjà. C'est ce qui a permis de prévoir que celui de LineageOS démarrerait.

## « Updater process ended with signal: 6 »

- **Cause** (lu, puis testé) : l'`update-binary` d'Android 17 exige `MADV_WIPEONFORK`. Le noyau 4.4.288 de TWRP ne l'a pas. Celui de LineageOS l'a (`mm/madvise.c`).
- **Preuve** (testé) : lancés sans argument dans TWRP, l'installateur de LineageOS 24 s'arrête avec le code 134, alors que celui d'/e/OS 4.1.1 démarre et réclame ses arguments (code 1).
- **Dégâts** : aucun, il s'arrête avant d'écrire.
- **Solutions** (testées) : passer par le recovery LineageOS avec le zip d'origine, ou remplacer l'installateur avec `outils/corrige-zip.py`.

## Chiffrement

Lu dans le fstab de chaque `vendor`, avec `outils/analyse-rom.py`.

| Système | `/data` chiffré |
|---|---|
| LineageOS 24 (13 octobre 2026) | non |
| /e/OS 4.1.1 (1er août 2026) | non |
| Samsung CWC3 | oui (`fileencryption=ice`) |

## Contrôler une installation

`outils/controle-rom.py` fabrique un script qui relit les partitions depuis TWRP. Résultat obtenu : vendor, boot, dtb et dtbo identiques à la ROM. Dans system, 508 zones sur 509 sont identiques, et la dernière diffère de 20 octets : date de montage, dernier point de montage et compteurs, écrits par le script de la ROM.

## Firmware Samsung

```
samloader download -m SM-A405FN -r XEF
```

- **Version utilisée :** A405FNXXU4CWC3, région XEF (France). Elle fait passer le bootloader en version 4, sans retour possible.
- **Retour complet : jamais fait jusqu'au bout.** L'écriture de BL, AP, CP et CSC s'est terminée sans erreur, mais RECOVERY avait été exclu, donc la boucle a continué.
- **Pour revenir vraiment en arrière**, n'exclure aucune partition. Le fichier `CSC_…` efface les données :

```
samloader flash -b BL_….tar.md5 -a AP_….tar.md5 -c CP_….tar.md5 -s CSC_….tar.md5
```

## Firmware des puces, utile pour Linux

Lu dans le `vendor` de LineageOS 24 avec `outils/extrait-partition.py` et `debugfs`. Les portages Linux en ont besoin, et LineageOS les a gardés :

- **Wi-Fi et Bluetooth :** `etc/wifi/mx140.bin`, `mx140_wlan.hcf`, `mx140_bt.hcf`
- **Son :** `firmware/calliope_sram.bin`, `calliope_dram.bin`
- **Caméras :** `firmware/fimc_is_lib.bin`, `fimc_is_rta.bin`, `setfile_2p6.bin`, `setfile_5e9.bin`, `setfile_2x5.bin`
