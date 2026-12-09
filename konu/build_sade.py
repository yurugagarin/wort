#!/usr/bin/env python3
"""Sade anlatım derleyici: konu/sade/gN.json → index.html içindeki <script id="ekd"> (var olanlar korunur, dosyadakiler üzerine yazılır).
Biçim: {"t":"başlık","b":[[tür,değer],…]}  türler: p paragraf · s ara başlık · th/t tablo başlığı/satırı · k aklında kalsın ·
x [Almanca, Türkçe] örnek · w [yanlış, doğru, not] sık hata · q [soru, cevap] hızlı test. *…* kalın."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / 'index.html'
KIND = {'p', 's', 'th', 't', 'k', 'x', 'w', 'q'}
s = HTML.read_text(encoding='utf-8')
m = re.search(r'(<script type="application/json" id="ekd">)(.*?)(</script>)', s, re.S)
ek = json.loads(m.group(2))
errs = []
for fp in sorted((ROOT / 'konu' / 'sade').glob('g*.json')):
    d = json.loads(fp.read_text(encoding='utf-8'))
    if not d.get('t') or not isinstance(d.get('b'), list): errs.append(f'{fp.name}: t/b yok'); continue
    for i, blk in enumerate(d['b']):
        if not isinstance(blk, list) or len(blk) != 2 or blk[0] not in KIND: errs.append(f'{fp.name}:{i}: blok bozuk {blk!r:.60}'); continue
        k, v = blk
        if k in ('p', 's', 'k') and not isinstance(v, str): errs.append(f'{fp.name}:{i}: {k} metin olmalı')
        if k in ('x', 'q') and (not isinstance(v, list) or len(v) != 2): errs.append(f'{fp.name}:{i}: {k} iki öğe olmalı')
        if k == 'w' and (not isinstance(v, list) or len(v) not in (2, 3)): errs.append(f'{fp.name}:{i}: w 2-3 öğe olmalı')
        if k in ('t', 'th') and not isinstance(v, list): errs.append(f'{fp.name}:{i}: tablo satırı liste olmalı')
    ek[fp.stem] = d
if errs: print('\n'.join(errs)); sys.exit(1)
out = json.dumps(ek, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
s = s[:m.start(2)] + out + s[m.end(2):]
HTML.write_text(s, encoding='utf-8')
print('sade anlatım:', len(ek), 'konu ·', ', '.join(sorted(ek, key=lambda k: int(k[1:]))))
