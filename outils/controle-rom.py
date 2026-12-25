# prepare le controle d'une ROM installee : empreintes attendues + script qui relit le telephone
# usage : controle-rom.py rom.zip script-a-envoyer.sh
import zipfile, brotli, hashlib, sys
z = zipfile.ZipFile(sys.argv[1]); sh = ['#!/system/bin/sh']
for p in ('system', 'vendor'):
    d = brotli.Decompressor(); h = hashlib.sha256(); n = 0
    with z.open(p + '.new.dat.br') as f:
        while c := f.read(8 << 20):
            x = d.process(c); h.update(x); n += len(x)
    cmds = []; blocs = 0
    for l in z.read(p + '.transfer.list').decode().split('\n')[4:]:
        a = l.split()
        if a and a[0] == 'new':
            r = [int(v) for v in a[1].split(',')][1:]
            for s, e in zip(r[::2], r[1::2]):
                cmds.append('dd if=/dev/block/by-name/%s bs=4096 skip=%d count=%d 2>/dev/null' % (p, s, e - s)); blocs += e - s
    assert blocs * 4096 == n, (p, blocs * 4096, n)
    sh.append('g=$( { %s; } | sha256sum | cut -c1-64 )' % '; '.join(cmds))
    sh.append('[ "$g" = %s ] && echo "%s : identique (%d Mo relus)" || echo "%s : DIFFERENT $g"' % (h.hexdigest(), p, n >> 20, p))
for p in ('boot', 'dtb', 'dtbo'):
    b = z.read(p + '.img')
    sh.append('g=$(head -c %d /dev/block/by-name/%s | sha256sum | cut -c1-64)' % (len(b), p))
    sh.append('[ "$g" = %s ] && echo "%s : identique (%d octets)" || echo "%s : DIFFERENT $g"' % (hashlib.sha256(b).hexdigest(), p, len(b), p))
open(sys.argv[2], 'w').write('\n'.join(sh) + '\n'); print('script pret,', len(sh), 'lignes')
