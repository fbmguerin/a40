# lit une ROM (new.dat.br) sans l'installer : /data chiffre ou non, proprietes, traces d'applis Google
# usage : analyse-rom.py rom.zip partition
import zipfile, brotli, sys
z = zipfile.ZipFile(sys.argv[1]); part = sys.argv[2]
d = brotli.Decompressor(); f = z.open(part + '.new.dat.br')
tail = b''; n = 0; lignes = {}; compte = {}
cles = (b'by-name/userdata', b'ro.product.cpu.abilist=', b'ro.lineage.version=', b'ro.build.version.release=',
        b'ro.build.version.security_patch=', b'ro.build.type=', b'ro.vendor.build.security_patch=',
        b'ro.zygote=', b'ro.crypto.', b'ro.build.selinux=', b'ro.product.first_api_level=', b'lineage.updater.uri=', b'ro.build.date=')
apps = (b'com.google.android.gms', b'com.android.vending', b'org.microg', b'com.google.android.gsf', b'org.lineageos.updater')
while True:
    c = f.read(4 << 20)
    if not c: break
    x = d.process(c); b = tail + x; n += len(x)
    for k in cles:
        i = b.find(k)
        while i >= 0:
            a = max(b.rfind(b'\n', max(0, i - 200), i), b.rfind(b'\0', max(0, i - 200), i)) + 1
            fins = [y for y in (b.find(b'\n', i), b.find(b'\0', i)) if y > 0]
            l = b[a:min(fins + [i + 400])]
            if len(l) < 420 and all(9 <= o < 127 for o in l): lignes[l] = 1
            i = b.find(k, i + len(k))
    for k in apps: compte[k] = compte.get(k, 0) + x.count(k)
    tail = b[-1024:]
print('==', part, n >> 20, 'Mo')
for l in lignes:
    t = l.decode('latin1').strip()
    print('  ', t[:300])
    if '/data' in t and 'by-name/userdata' in t and ('ext4' in t or 'f2fs' in t):
        print('      -> chiffrement :', 'OUI' if 'fileencryption=' in t else 'NON')
print('   mentions :', {k.decode(): v for k, v in compte.items()})
