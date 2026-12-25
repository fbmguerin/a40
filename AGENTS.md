# Galaxy A40 (SM-A405FN) : reprendre le projet

Fichier destiné à une IA, ou à un humain pressé. À lire en entier avant la première commande : il évite de refaire une nuit d'essais. État au 25 décembre 2026.

## Où on en est

- **LineageOS 24** (Android 17, build non officiel du 13 octobre 2026) est installé et démarre.
- **Le recovery LineageOS** a remplacé TWRP. Il a réinstallé le zip d'origine par `adb sideload`, sans correction.
- **VBMETA est vide** (vérification coupée) et le bootloader est déverrouillé. Les deux doivent le rester.
- **Prochaine étape :** la liste « À tester » de [docs/pistes.md](docs/pistes.md).

## Où trouver quoi

| Besoin | Fichier |
|---|---|
| Installer la ROM, éviter les pièges | [README.md](README.md) |
| Partitions, bootloader, recoveries essayés, erreurs expliquées | [docs/technique.md](docs/technique.md) |
| Suite possible : tests, Linux, Android 18 | [docs/pistes.md](docs/pistes.md) |
| Scripts, avec leur usage en tête de fichier | `outils/` |

## Règles avant d'écrire sur le téléphone

1. Demander l'accord du propriétaire avant chaque écriture, en nommant la partition et le fichier.
2. Vérifier le modèle, l'empreinte du fichier et sa taille par rapport à la partition.
3. Garder un recovery qui marche prêt à être réécrit. Changer une seule chose à la fois.
4. Ne jamais écrire BOOTLOADER, CM, PARAM, EFS, SEC_EFS, CPEFS, m9kefs, PERSISTENT ni STEADY à la main : risque de téléphone mort ou d'IMEI perdu.
5. Ne jamais reverrouiller le bootloader ni désactiver « Déverrouillage OEM ».
6. Sauvegarder les partitions IMEI et réseau avant le premier flash (commande dans le README).
7. Ne jamais publier ces sauvegardes, le numéro de série, ni un journal brut d'`adb`, de TWRP ou de `samloader` : le numéro de série y figure.

## Déjà établi, à ne pas refaire

- **Boucle de démarrage :** un recovery qui plante suffit, même si Android est intact. Changer de recovery avant de toucher au reste.
- **Recoveries qui plantent ici :** TWRP 3.7.0_9-0 et celui d'/e/OS 4.1.1.
- **« signal: 6 » dans TWRP :** l'installateur d'Android 17 ne supporte pas le vieux noyau de TWRP. Utiliser le recovery LineageOS, ou `outils/corrige-zip.py`.
- **TWRP 3.6.1, OrangeFox R11.1 et PBRP 3.1.0 :** même noyau que TWRP 3.6.2, donc inutile de les essayer contre cette erreur.
- **`system` différent de la ROM après installation :** normal, seul l'en-tête change.
- **`04e8:685d` en USB :** mode download **ou** LineageOS. Regarder aussi `adb devices`.
- **Flash :** `samloader`, lancé en toute première commande après l'entrée en mode download. Sinon : « Transfer timed out ».
- **Linux :** deux portages avancés existent déjà. Ne pas repartir de zéro.

## Encore inconnu

- Pourquoi les deux recoveries ci-dessus plantent.
- Ce qui fait passer `KG STATE` de `Prenormal` à `Checking`.
- Si le retour complet au firmware Samsung se passe bien : jamais fait jusqu'au bout.
- Si les arbres de compilation publics donnent exactement la ROM installée.

## Tenir ce dépôt

- Écrire en français, court. N'écrire « testé » que pour ce qui l'a été sur le téléphone, avec la date.
- Mettre à jour « Où on en est » à chaque changement sur le téléphone.
- `.gitignore` bloque tout par défaut : ajouter une exception pour chaque nouveau type de fichier à publier.
