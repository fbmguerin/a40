# Suite possible

## 1. À tester sur LineageOS 24

Rien de tout ça n'a encore été vérifié. Noter le résultat et la date.

- [ ] Appel émis et reçu, en 4G (VoLTE) et en 3G
- [ ] SMS, données mobiles, deux SIM
- [ ] Wi-Fi, Bluetooth, GPS, NFC
- [ ] Empreinte, appareils photo, vidéo
- [ ] Haut-parleur, écouteur, micro, prise casque
- [ ] Carte microSD, recharge, autonomie
- [ ] Mise à jour lancée depuis Paramètres → Système → Updater

## 2. Linux : faisable dès maintenant

Deux portages actifs existent. Ce tableau vient de leurs notices et de leurs commits : **aucun n'a été testé ici.**

| | Debian 13 | Gentoo |
|---|---|---|
| Dépôt | [mskvortsov/debian-a405f](https://github.com/mskvortsov/debian-a405f) | [qcom-toolbox/a40-gentoo](https://github.com/qcom-toolbox/a40-gentoo) |
| Noyau | 7.3.5 ([linux-a405f](https://github.com/mskvortsov/linux-a405f), branche `a405f`) | 7.4 (patch sur v7.4-rc4, plus des modules à part) |
| Image prête | oui, version 20261119 | non, à compiler |
| Interface | aucune annoncée, accès par SSH | Plasma Mobile |
| Écran, tactile, GPU | oui | oui |
| Wi-Fi, Bluetooth, batterie, charge | oui | oui |
| SMS et données mobiles | oui, avec [shannon](https://github.com/mskvortsov/shannon) | non |
| Haut-parleur, micro | non | oui |
| Caméras, capteurs, vibreur | non | oui, photo basique |
| Appels, GPS, empreinte | non annoncés | non |

**L'idée la plus prometteuse est de réunir les deux.** Debian apporte le modem. Gentoo apporte le son, les capteurs, la photo et l'interface. Les deux dépôts sont en GPL-2.0.

1. Installer l'image Debian telle quelle, puis vérifier écran, tactile, Wi-Fi, SMS et données.
2. Ajouter une interface mobile.
3. Reprendre sur le noyau de Debian les modules de Gentoo : `mainline/a40-abox` (son), `mainline/sensors`, `mainline/haptic`, `mainline/camera`.
4. Chercher comment passer des appels : la commande côté modem, puis le son entre le modem et la puce audio. C'est le vrai manque, aucun des deux projets ne l'annonce.

**Avant d'essayer :**

- Ça remplace BOOT et USERDATA, donc LineageOS et toutes les données. RECOVERY n'est pas touché.
- Retour prévu : recovery LineageOS, effacer les données, puis `adb sideload` du zip d'origine. Non testé dans ce sens.
- Démarrer une fois LineageOS normalement avant d'écrire un nouveau BOOT (voir `REBOOT_MODE` dans [technique.md](technique.md)).
- Le `vendor` de LineageOS 24 contient déjà le firmware Wi-Fi, audio et photo. Pas besoin, en principe, de remettre celui de Samsung.
- L'image Debian accepte `root` avec le mot de passe `root` en SSH : le changer tout de suite.
- La notice Debian utilise Heimdall. Ici, c'est `samloader flash -p BOOT boot.img` qui est prévu.
- Elle écrit aussi `rootfs.img` avec `sudo dd` sur un disque USB : vérifier le nom du disque avec `lsblk`, une erreur efface le PC.
- Compiler le noyau ne demande pas une grosse machine : la notice Gentoo prévoit un volume de 14 Go.

## 3. LineageOS 25 (Android 18) : pas avant mi-2027

- **Pas de code avant la sortie.** Google ne publie les sources d'Android qu'aux [2e et 4e trimestres](https://source.android.com/docs/setup/download), et Android 18 est [prévu au 2e trimestre 2027](https://developer.android.com/blog/posts/the-first-beta-of-android-18).
- **Ce sera non officiel.** LineageOS [n'accepte plus les noyaux 4.4](https://lineageos.org/Changelog-32/) au-delà de la version 22.2, car les contournements deviennent trop lourds à maintenir.
- **Il faut une grosse machine :** [64 Go de RAM et 400 Go de disque](https://wiki.lineageos.org/devices/a21s/build/).

**Arbres de compilation publics, pour commencer :**

| Partie | Dépôt | Branche |
|---|---|---|
| Noyau | [Exynos7885-aosp/kernel_samsung_exynos7885](https://github.com/Exynos7885-aosp/kernel_samsung_exynos7885) | `lineage-24.0` |
| Commun à la puce | [device](https://github.com/Roynas-Android-Playground/device_samsung_exynos7885-common) et [vendor](https://github.com/Roynas-Android-Playground/vendor_samsung_exynos7885-common) `_samsung_exynos7885-common` | `lineage-24.0`, `cupcakes` |
| A40 | [device](https://github.com/Roynas-Android-Playground/device_samsung_a40) et [vendor](https://github.com/Roynas-Android-Playground/vendor_samsung_a40) `_samsung_a40` | `cupcakes` |

`cupcakes` semble être la branche Android 17 (derniers commits le 25 novembre 2026). À confirmer. Rien ne prouve non plus que la ROM installée vienne exactement de ces arbres.

**Première étape utile, possible dès maintenant :** recompiler LineageOS 24 pour l'A40 et obtenir une ROM qui démarre. Sans ça, inutile de viser Android 18.

**Contournements déjà présents :** le noyau 4.4 est annoncé comme un 5.10 au système BPF (arbre commun, 25 novembre 2026), et `MADV_WIPEONFORK` a été ajouté au noyau.

**À contacter :** Gabriel2392 (ROM et noyau, [discussion XDA](https://xdaforums.com/t/rom-unofficial-lineageos-24-0-cp2a-a40.4803069/)) et Royna2544 (arbres).

## 4. Surveiller le noyau 4.4

La ROM utilise le 4.4.302-cip115, d'après ses sources. La maintenance longue durée du 4.4 est [prévue jusqu'en janvier 2027](https://wiki.linuxfoundation.org/civilinfrastructureplatform/). Après, les correctifs de sécurité du noyau dépendront du développeur de la ROM.
