# Remplace SEULEMENT le programme d'installation (update-binary) d'une ROM par celui d'une autre ROM.
# Utile quand celui d'origine plante sous le vieux noyau de TWRP (signal 6, MADV_WIPEONFORK).
# Le contenu de la ROM n'est pas modifie : chaque fichier est recopie puis controle.
# usage : corrige-zip.py rom.zip installateur sortie.zip
#   installateur = un fichier update-binary, ou une autre ROM (.zip) dont on prend le sien
import sys, zipfile, shutil
UB = 'META-INF/com/google/android/update-binary'
rom, preteur, sortie = sys.argv[1:4]
binaire = zipfile.ZipFile(preteur).read(UB) if zipfile.is_zipfile(preteur) else open(preteur, 'rb').read()
assert binaire[:4] == b'\x7fELF', 'ce fichier n est pas un programme'
assert b'MADV_WIPEONFORK' not in binaire, 'cet installateur aurait le meme probleme'
with zipfile.ZipFile(rom) as a, zipfile.ZipFile(sortie, 'w', allowZip64=False) as b:
    for i in a.infolist():
        n = zipfile.ZipInfo(i.filename, i.date_time)
        n.compress_type, n.external_attr, n.create_system = i.compress_type, i.external_attr, i.create_system
        if i.filename == UB:
            b.writestr(n, binaire)
        elif i.is_dir():
            b.writestr(n, b'')
        else:
            n.file_size = i.file_size
            with a.open(i) as x, b.open(n, 'w') as y:
                shutil.copyfileobj(x, y, 8 << 20)
with zipfile.ZipFile(rom) as a, zipfile.ZipFile(sortie) as b:
    ca, cb = ({i.filename: (i.CRC, i.file_size, i.compress_type) for i in z.infolist()} for z in (a, b))
    diff = [k for k in ca if ca[k] != cb.get(k)] + [k for k in cb if k not in ca]
print('fichiers :', len(cb), '| differents de l original :', diff)
assert diff == [UB]
