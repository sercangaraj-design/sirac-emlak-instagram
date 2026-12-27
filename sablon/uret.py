#!/usr/bin/env python3
"""Kullanım: python3 sablon/uret.py 2026-12-28
gunler/<tarih>/icerik.json -> 01.jpg..07.jpg + gonderi.json (onay: false)"""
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
    t = sys.argv[1]; d = datetime.date.fromisoformat(t); g = K / "gunler" / t
    v = json.loads((g / "icerik.json").read_text("utf-8")); B = v["bilgiler"]
    if len(B) != 7: dur("tam 7 bilgi gerekli")
    if len({b["baslik"].strip().lower() for b in B}) != 7: dur("başlıklar birbirinden farklı olmalı")
    for b in B:
        for a in ("etiket", "baslik", "metin", "kaynak", "kaynak_url"):
            if not str(b.get(a, "")).strip(): dur(f"{b.get('baslik')}: {a} boş")
    et = v["etiketler"]
    if len(et) != 5 or any(not re.fullmatch(r"#\w+", e) for e in et): dur("tam 5 hashtag gerekli")
    ac = f"{v['aciklama'].strip()}\n\n{d.day} {AY[d.month-1]} {d.year} • Sıraç Emlak\n{' '.join(et)}"
    if len(ac) > 2200: dur("açıklama 2200 karakteri aşıyor")
    font = "".join(f"@font-face{{font-family:M;font-weight:{w};src:url({K.as_uri()}/sablon/font/montserrat-{s}-{w}-normal.woff2);unicode-range:{r}}}"
        for w in (500, 700, 800) for s, r in (("latin", "U+0000-00FF,U+0131,U+2000-206F"), ("latin-ext", "U+0100-0130,U+0132-02FF,U+20A0-20CF")))
    css = font + """*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0b0b0b;color:#fff;font-family:M;position:relative;overflow:hidden}
.p{position:absolute;inset:0 0 auto 0;height:640px;background:#191714}.p img{width:100%;height:100%;object-fit:cover;display:block}
.p:after{content:"";position:absolute;inset:0;background:linear-gradient(#0b0b0bd0,#0b0b0b00 42%,#0b0b0b00 62%,#0b0b0b)}
.l{position:absolute;top:56px;right:64px;width:290px}.n{position:absolute;top:60px;left:64px;font-size:34px;font-weight:700;color:#e0b64a}
.c{position:absolute;left:64px;right:64px;top:655px}.t{display:inline-block;background:#e0b64a;color:#0b0b0b;font-weight:800;font-size:28px;padding:12px 24px}
h1{font-size:70px;line-height:1.12;font-weight:800;margin:28px 0 26px;text-wrap:balance}p{font-size:36px;line-height:1.45;font-weight:500;color:#ececec}
.f{position:absolute;left:64px;right:64px;bottom:52px;border-top:3px solid #e0b64a;padding-top:24px;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:27px;font-weight:500;line-height:1.4}
.f b{color:#e0b64a;font-weight:700;font-size:31px}.f div:last-child{text-align:right;max-width:520px}"""
    e, url = html.escape, []
    with sync_playwright() as p:
        br = p.chromium.launch(); s = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, b in enumerate(B, 1):
            f = b.get("fotograf")
            if f and not (K / f).is_file(): dur(f"fotoğraf yok: {f}")
            ust = f'<img src="{(K/f).as_uri()}">' if f else cizim(i)
            h = g / "_s.html"
            h.write_text(f"""<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><style>{css}</style><body><div class="p">{ust}</div><img class="l" src="{K.as_uri()}/sablon/logo.png"><div class="n">{i} / 7</div>
<div class="c"><div class="t">{e(b['etiket'])}</div><h1>{e(b['baslik'])}</h1><p>{e(b['metin'])}</p></div>
<div class="f"><div><b>@edirnesiracemlak</b><br>{d.day} {AY[d.month-1]} {d.year}</div><div>Kaynak:<br>{e(b['kaynak'])}</div></div></body></html>""", "utf-8")
            s.goto(h.as_uri()); s.evaluate("document.fonts.ready")
            sigdi = s.evaluate("""()=>{const c=document.querySelector('.c'),f=document.querySelector('.f'),h=document.querySelector('h1'),p=document.querySelector('p');
              let a=70,b=36;const ok=()=>c.getBoundingClientRect().bottom<=f.getBoundingClientRect().top-28&&h.scrollWidth<=h.clientWidth;
              while(!ok()&&(a>50||b>30)){if(a>50)a-=2;if(b>30&&a<62)b-=1;h.style.fontSize=a+'px';p.style.fontSize=b+'px'}return ok()}""")
            if not sigdi: dur(f"{i}. görselin yazısı sığmıyor, kısaltın")
            j = g / f"{i:02d}.jpg"; s.screenshot(path=str(j), type="jpeg", quality=92)
            url.append(f"{HAM}gunler/{t}/{j.name}?v={hashlib.sha256(j.read_bytes()).hexdigest()[:10]}")
            h.unlink()
        br.close()
    (g / "gonderi.json").write_text(json.dumps({"tarih": t, "onay": False, "aciklama": ac, "gorseller": url}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("Tamam:", g)
main()
