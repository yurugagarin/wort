#!/usr/bin/env python3
"""Sade anlatım derleyici: konu/sade/gN.json → index.html içindeki <script id="ekd"> (var olanlar korunur, dosyadakiler üzerine yazılır).
Biçim: {"t":"başlık","b":[[tür,değer],…]}  türler: p paragraf · s ara başlık · th/t tablo başlığı/satırı · k aklında kalsın ·
x [Almanca, Türkçe] örnek · w [yanlış, doğru, not] sık hata · q [soru, cevap] hızlı test. *…* kalın."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / 'index.html'
KIND = {'p', 's', 'th', 't', 'k', 'x', 'w', 'q', 'h', 'b', 'd', 'm', 'n', 'c', 'u', 'pl'}
# yeni türler (anlatım örnekleri): h [no, başlık, alt başlık] · b [Türkçe, Almanca, not] köprü · d [satırlar] deftere yaz ·
# m [başlık, metin] hafıza ipucu · n metin dikkat · c [maddeler] ön bilgi · u [başlık, sınav bölümü, [Almanca satırlar], Türkçe] durum kartı ·
# pl [[etiket, metin], …] plan. "vs": [{k, n, d, t, b}] aynı konunun birden çok anlatımı.
s = HTML.read_text(encoding='utf-8')
m = re.search(r'(<script type="application/json" id="ekd">)(.*?)(</script>)', s, re.S)
ek = json.loads(m.group(2))
errs = []
for fp in sorted((ROOT / 'konu' / 'sade').glob('g*.json')):
    d = json.loads(fp.read_text(encoding='utf-8'))
    if not d.get('t') or not isinstance(d.get('b'), list): errs.append(f'{fp.name}: t/b yok'); continue
    allb = list(enumerate(d['b'])) + [(f"vs{j}:{i}", blk) for j, v in enumerate(d.get('vs') or []) for i, blk in enumerate(v.get('b') or [])]
    for j, v in enumerate(d.get('vs') or []):
        if not v.get('n') or not v.get('t') or not isinstance(v.get('b'), list): errs.append(f'{fp.name}: vs{j} n/t/b yok')
    for i, blk in allb:
        if not isinstance(blk, list) or len(blk) != 2 or blk[0] not in KIND: errs.append(f'{fp.name}:{i}: blok bozuk {blk!r:.60}'); continue
        k, v = blk
        if k in ('p', 's', 'k') and not isinstance(v, str): errs.append(f'{fp.name}:{i}: {k} metin olmalı')
        if k in ('x', 'q') and (not isinstance(v, list) or len(v) != 2): errs.append(f'{fp.name}:{i}: {k} iki öğe olmalı')
        if k == 'w' and (not isinstance(v, list) or len(v) not in (2, 3)): errs.append(f'{fp.name}:{i}: w 2-3 öğe olmalı')
        if k in ('t', 'th') and not isinstance(v, list): errs.append(f'{fp.name}:{i}: tablo satırı liste olmalı')
        if k in ('h', 'b') and (not isinstance(v, list) or len(v) not in (2, 3)): errs.append(f'{fp.name}:{i}: {k} 2-3 öğe olmalı')
        if k == 'm' and (not isinstance(v, list) or len(v) != 2): errs.append(f'{fp.name}:{i}: m iki öğe olmalı')
        if k in ('d', 'c') and not isinstance(v, list): errs.append(f'{fp.name}:{i}: {k} liste olmalı')
        if k == 'n' and not isinstance(v, str): errs.append(f'{fp.name}:{i}: n metin olmalı')
        if k == 'u' and (not isinstance(v, list) or len(v) != 4 or not isinstance(v[2], list)): errs.append(f'{fp.name}:{i}: u [başlık, bölüm, [satırlar], Türkçe] olmalı')
        if k == 'pl' and (not isinstance(v, list) or any(not isinstance(r, list) or len(r) != 2 for r in v)): errs.append(f'{fp.name}:{i}: pl [[etiket, metin]] olmalı')
    ek[fp.stem] = d
if errs: print('\n'.join(errs)); sys.exit(1)
out = json.dumps(ek, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
s = s[:m.start(2)] + out + s[m.end(2):]
HTML.write_text(s, encoding='utf-8')
print('sade anlatım:', len(ek), 'konu ·', ', '.join(sorted(ek, key=lambda k: int(k[1:]))))
