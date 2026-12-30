#!/usr/bin/env python3
"""Kullanım: python3 sablon/uret.py 2026-12-28
gunler/<tarih>/icerik.json -> 01.jpg..07.jpg + gonderi.json (onay: false)
Son dakika (tek görsel): python3 sablon/uret.py 2027-01-21-sondakika"""
import json, sys, html, hashlib, datetime, pathlib, re
from playwright.sync_api import sync_playwright
K = pathlib.Path(__file__).resolve().parent.parent
HAM = "https://raw.githubusercontent.com/sercangaraj-design/sirac-emlak-instagram/main/"
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()

def dur(m): sys.exit("HATA: " + m)

def cizim(i):
    # fotoğraf yoksa: altın çizgili bina silueti
    b, x = [], 40
    boy = [250, 340, 200, 420, 290, 370, 230, 310]
    for k in range(8):
        h = boy[(k + i * 3) % 8]; y = 600 - h
        b.append(f'<rect x="{x}" y="{y}" width="112" height="{h}"/>')
        for r in range(y + 28, 570, 46):
            b += [f'<rect x="{x+18+c*30}" y="{r}" width="16" height="22"/>' for c in range(3)]
        x += 127
    return f'<svg viewBox="0 0 1080 640" width="1080" height="640" fill="none" stroke="#e0b64a" stroke-opacity=".38" stroke-width="2.5">{"".join(b)}</svg>'

def main():
    if len(sys.argv) != 2: dur("tarih verin, örn. 2026-12-28")
    t = sys.argv[1]; son = t.endswith("-sondakika"); adet = 1 if son else 7; d = datetime.date.fromisoformat(t[:10]); g = K / "gunler" / t
    v = json.loads((g / "icerik.json").read_text("utf-8")); B = v["bilgiler"]
    if len(B) != adet: dur(f"tam {adet} bilgi gerekli")
    if len({b["baslik"].strip().lower() for b in B}) != adet: dur("başlıklar birbirinden farklı olmalı")
    for b in B:
        for a in ("etiket", "baslik", "metin", "kaynak", "kaynak_url"):
            if not str(b.get(a, "")).strip(): dur(f"{b.get('baslik')}: {a} boş")
    et = v["etiketler"]
    if len(et) != 5 or any(not re.fullmatch(r"#\w+", e) for e in et): dur("tam 5 hashtag gerekli")
    ac = f"{v['aciklama'].strip()}\n\n{d.day} {AY[d.month-1]} {d.year} • Sıraç Emlak\n{' '.join(et)}"
    if len(ac) > 2200: dur("açıklama 2200 karakteri aşıyor")
    font = "".join(f"@font-face{{font-family:F;font-weight:{w};src:url({K.as_uri()}/sablon/font/montserrat-{s}-{w}-normal.woff2);unicode-range:{r}}}"
        for w in (400, 600, 700) for s, r in (("latin", "U+0000-00FF,U+0131,U+2000-206F"), ("latin-ext", "U+0100-0130,U+0132-02FF,U+20A0-20CF")))
    css = font + """*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0b0b0c;color:#fff;font-family:F;position:relative;overflow:hidden}
.p{position:absolute;inset:0 0 auto 0;height:740px;background:#141210}.p img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}
.p:after{content:"";position:absolute;inset:0;background:radial-gradient(560px 290px at 100% 0,#0b0b0cf0 38%,#0b0b0c00),linear-gradient(#0b0b0c00 62%,#0b0b0cd8 88%,#0b0b0c 97%)}
.l{position:absolute;top:48px;right:48px;width:252px}
.c{position:absolute;left:56px;right:56px;top:676px}.t{color:#f3c55f;font-weight:700;font-size:46px;letter-spacing:.2em;line-height:1.2;white-space:nowrap}
h1{font-size:80px;line-height:1.08;font-weight:700;letter-spacing:-.02em;margin:26px 0 30px;text-wrap:balance}p{font-size:45px;line-height:1.36;font-weight:400}
.k{position:absolute;left:56px;right:56px;bottom:200px;font-size:36px;color:#f3c55f;white-space:nowrap}
.f{position:absolute;left:56px;right:56px;bottom:76px;border-top:3px solid #f3c55f;padding-top:42px;display:flex;justify-content:space-between;font-size:38px;line-height:1.1}"""
    e, url = html.escape, []
    with sync_playwright() as p:
        br = p.chromium.launch(); s = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, b in enumerate(B, 1):
            f = b.get("fotograf")
            if f and not (K / f).is_file(): dur(f"fotoğraf yok: {f}")
            ust = f'<img src="{(K/f).as_uri()}">' if f else cizim(i)
            h = g / "_s.html"
            h.write_text(f"""<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><style>{css}</style><body><div class="p">{ust}</div><img class="l" src="{K.as_uri()}/sablon/logo.png">
<div class="c"><div class="t">{e(b['etiket'])}</div><h1>{e(b['baslik'])}</h1><p>{e(b['metin'])}</p></div><div class="k">{e(b['kaynak'])}</div>
<div class="f"><div>@edirnesiracemlak</div><div>{d:%d.%m.%Y}</div></div></body></html>""", "utf-8")
            s.goto(h.as_uri()); s.evaluate("document.fonts.ready")
            if not s.evaluate("()=>document.querySelector('.l').naturalWidth>0"): dur("logo yüklenemedi")
            sigdi = s.evaluate("""()=>{const q=x=>document.querySelector(x),c=q('.c'),k=q('.k'),h=q('h1'),p=q('p'),t=q('.t');
              let e=46;while(t.scrollWidth>t.clientWidth&&e>30){e-=2;t.style.fontSize=e+'px'}
              let a=80,b=45;const satir=()=>Math.round(h.offsetHeight/(a*1.08)),sig=()=>c.getBoundingClientRect().bottom<=k.getBoundingClientRect().top-24&&h.scrollWidth<=h.clientWidth&&satir()<=2;
              while(satir()>1&&a>66){a-=2;h.style.fontSize=a+'px'}
              if(satir()>1){a=76;h.style.fontSize='76px'}
              while(!sig()&&(a>60||b>36)){if(a>60)a-=2;if(b>36)b-=1;h.style.fontSize=a+'px';p.style.fontSize=b+'px'}
              return sig()&&k.scrollWidth<=k.clientWidth&&t.scrollWidth<=t.clientWidth}""")
            if not sigdi: dur(f"{i}. görselin yazısı sığmıyor, kısaltın")
            j = g / f"{i:02d}.jpg"; s.screenshot(path=str(j), type="jpeg", quality=92)
            url.append(f"{HAM}gunler/{t}/{j.name}?v={hashlib.sha256(j.read_bytes()).hexdigest()[:10]}")
            h.unlink()
        br.close()
    (g / "gonderi.json").write_text(json.dumps({"tarih": t[:10], "onay": False, "aciklama": ac, "gorseller": url}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("Tamam:", g)
main()
