#!/usr/bin/env python3
"""Uzun anlatım derleyici: konu/uzun/gN.json → index.html içindeki <script type="application/json" id="ekl">.
Hata varsa hiçbir şey yazmaz. Biçim sade anlatımla aynı: {"t": "başlık", "b": [[tür, değer], …]}.

Türler
  p paragraf · s ara başlık · k aklında kalsın (metin)
  th / t tablo başlığı / satırı (hücre listesi; "!" ile başlayan hücre sarı)
  x [Almanca, Türkçe] örnek · w [yanlış, doğru, neden] sık hata · q [soru, cevap]
  h [no, başlık, alt başlık] · b [Türkçe, Almanca, not] köprü · n dikkat (metin) · c [maddeler]
  u [durum, etiket (boş olabilir), [Almanca satırlar], Türkçe] · m [başlık, metin] kanca · pl [[etiket, metin], …]
  tk [[etiket, metin], …] konu tek kartta · ik [[başlık, [maddeler]], [başlık, [maddeler]]] iki kart yan yana
Şablon: ilk blok tk; h başlıkları "1"…"8" sırasıyla. *…* kalın (çift sayıda * olmalı)."""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / 'index.html'
KIND = {'p', 's', 'k', 'th', 't', 'x', 'w', 'q', 'h', 'b', 'n', 'c', 'u', 'm', 'pl', 'tk', 'ik', 'd'}


def strs(v):
    """bir değerin içindeki bütün metinler"""
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from strs(x)


def check(name, d):
    e = []
    if not isinstance(d.get('t'), str) or not d['t'].strip():
        e.append(f'{name}: t (başlık) yok')
    B = d.get('b')
    if not isinstance(B, list) or not B:
        return e + [f'{name}: b yok']
    hs = []
    for i, blk in enumerate(B):
        w = f'{name}:{i}'
        if not isinstance(blk, list) or len(blk) != 2 or blk[0] not in KIND:
            e.append(f'{w}: blok bozuk {blk!r:.70}')
            continue
        k, v = blk
        if k in ('p', 's', 'k', 'n') and (not isinstance(v, str) or not v.strip()):
            e.append(f'{w}: {k} metin olmalı')
        elif k in ('t', 'th') and (not isinstance(v, list) or not v or not all(isinstance(c, str) for c in v)):
            e.append(f'{w}: {k} hücre listesi olmalı')
        elif k in ('x', 'q') and (not isinstance(v, list) or len(v) != 2):
            e.append(f'{w}: {k} iki öğe olmalı')
        elif k == 'w' and (not isinstance(v, list) or len(v) not in (2, 3)):
            e.append(f'{w}: w 2-3 öğe olmalı')
        elif k in ('h', 'b') and (not isinstance(v, list) or len(v) not in (2, 3)):
            e.append(f'{w}: {k} 2-3 öğe olmalı')
        elif k == 'm' and (not isinstance(v, list) or len(v) != 2):
            e.append(f'{w}: m [başlık, metin] olmalı')
        elif k in ('c', 'd') and (not isinstance(v, list) or not v):
            e.append(f'{w}: {k} madde listesi olmalı')
        elif k == 'u' and (not isinstance(v, list) or len(v) != 4 or not isinstance(v[2], list) or not v[2]):
            e.append(f'{w}: u [durum, etiket, [satırlar], Türkçe] olmalı')
        elif k in ('pl', 'tk') and (not isinstance(v, list) or not v or any(not isinstance(r, list) or len(r) != 2 for r in v)):
            e.append(f'{w}: {k} [[etiket, metin], …] olmalı')
        elif k == 'ik' and (not isinstance(v, list) or len(v) != 2 or any(
                not isinstance(c, list) or len(c) != 2 or not isinstance(c[1], list) or not c[1] for c in v)):
            e.append(f'{w}: ik [[başlık, [maddeler]], [başlık, [maddeler]]] olmalı')
        if k == 'h' and isinstance(v, list) and v:
            hs.append(str(v[0]))
        for txt in strs(v):
            if txt.count('*') % 2:
                e.append(f'{w}: kapanmamış * → {txt[:60]!r}')
            if txt.startswith('!') and k != 't':
                e.append(f'{w}: "!" yalnız tablo hücresinde')
    if B and isinstance(B[0], list) and B[0][0] != 'tk':
        e.append(f'{name}: ilk blok tk (konu tek kartta) olmalı')
    if hs != [str(i) for i in range(1, 9)]:
        e.append(f'{name}: h başlıkları 1…8 sırasıyla olmalı, bulunan: {hs}')
    return e


def main():
    s = HTML.read_text(encoding='utf-8')
    data, errs = {}, []
    for fp in sorted((ROOT / 'konu' / 'uzun').glob('g*.json'), key=lambda p: int(p.stem[1:])):
        try:
            d = json.loads(fp.read_text(encoding='utf-8'))
        except Exception as ex:
            errs.append(f'{fp.name}: JSON okunamadı: {ex}')
            continue
        errs += check(fp.name, d)
        data[fp.stem] = {'t': d['t'], 'b': d['b']}
    if errs:
        print('\n'.join(errs))
        print(f'{len(errs)} hata · index.html değişmedi')
        sys.exit(1)
    out = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    tag = '<script type="application/json" id="ekl">'
    m = re.search(r'(<script type="application/json" id="ekl">)(.*?)(</script>)', s, re.S)
    if m:
        s = s[:m.start(2)] + out + s[m.end(2):]
    else:
        a = re.search(r'<script type="application/json" id="ekd">.*?</script>', s, re.S)
        if not a:
            print('ekd bulunamadı · index.html değişmedi')
            sys.exit(1)
        s = s[:a.end()] + '\n' + tag + out + '</script>' + s[a.end():]
    HTML.write_text(s, encoding='utf-8')
    print('uzun anlatım:', len(data), 'konu ·', ', '.join(data))


if __name__ == '__main__':
    main()
