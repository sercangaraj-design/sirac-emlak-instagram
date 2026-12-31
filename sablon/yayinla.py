#!/usr/bin/env python3
"""Onaylı günlük gönderiyi Instagram'da bir kez paylaşır. 'test' ile yalnızca bağlantıyı dener."""
import json, os, re, sys, time, datetime, pathlib, subprocess, urllib.request, urllib.parse, urllib.error
K = pathlib.Path(os.environ.get("KLASOR") or pathlib.Path(__file__).resolve().parent.parent)
IG = os.environ.get("IG_ADRES", "https://graph.facebook.com/v26.0")
HAM = "https://raw.githubusercontent.com/sercangaraj-design/sirac-emlak-instagram/main/gunler/"
SAYFA = "1316783731524264"  # Sıraç Emlak Facebook sayfası (Instagram buna bağlı)
BEKLE = float(os.environ.get("BEKLE", "10"))
ANAHTAR = os.environ.get("IG_TOKEN", "").strip()

class Dur(Exception): pass

def ig(yol, **veri):
    d = urllib.parse.urlencode(veri).encode() if veri else None
    r = urllib.request.Request(f"{IG}/{yol}", d, {"Authorization": "Bearer " + ANAHTAR})
    try:
        with urllib.request.urlopen(r, timeout=60) as c: return json.load(c)
    except urllib.error.HTTPError as e:
        try: m = json.load(e)["error"]["message"]
        except Exception: m = "ayrıntı yok"
        raise Dur(f"Instagram {e.code}: {str(m).replace(ANAHTAR, '***')[:300]}")

def git(*a):
    r = subprocess.run(["git", "-C", str(K), *a], capture_output=True, text=True)
    if r.returncode: raise Dur(f"git {a[0]} başarısız")

def kaydet(dosya, veri, mesaj):
    dosya.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")
    git("add", str(dosya)); git("commit", "-m", mesaj); git("push", "origin", "HEAD:main")

def hazir(kimlik):
    for _ in range(30):
        s = ig(f"{kimlik}?fields=status_code").get("status_code")
        if s == "FINISHED": return
        if s in ("ERROR", "EXPIRED"): raise Dur("Instagram görseli işleyemedi")
        time.sleep(BEKLE)
    raise Dur("Instagram görselleri zamanında hazırlamadı")

def hesap():
    if not ANAHTAR: raise Dur("IG_TOKEN anahtarı GitHub'a girilmemiş")
    h = ig(f"{SAYFA}?fields=instagram_business_account{{id,username}}").get("instagram_business_account") or {}
    if str(h.get("username", "")).lower() != "edirnesiracemlak": raise Dur("Bağlı hesap @edirnesiracemlak değil")
    return str(h["id"])

def main():
    if sys.argv[1:] == ["test"]:
        ben = hesap()
        # yayınlanmayan bir taslak: yalnızca paylaşma iznini dener, Instagram kendiliğinden siler
        hazir(ig(f"{ben}/media", image_url=HAM.replace("gunler/", "sablon/deneme.jpg"), is_carousel_item="true")["id"])
        return print("Bağlantı ve paylaşma izni tamam: @edirnesiracemlak. Paylaşım yapılmadı.")
    git("pull", "--rebase", "origin", "main")
    an = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))
    t = os.environ.get("TARIH") or an.strftime("%Y-%m-%d"); saat = int(os.environ.get("SAAT") or an.hour)
    hatalar = []
    for ad, adet in ((t + "-sondakika", 1), (t, 7)):
        try: print(f"[{ad}]", gonderi(ad, adet, t, an, saat), flush=True)
        except Exception as e: hatalar.append(f"{ad}: {e if isinstance(e, Dur) else type(e).__name__}")
    if hatalar: raise Dur(" | ".join(hatalar))

def gonderi(ad, adet, t, an, saat):
    g = K / "gunler" / ad; f = g / "gonderi.json"; kilit = g / "yayin.json"
    if adet == 7:
        # gonderi.json içinde "saat": 9 yazıyorsa o gün 9.00'da, yoksa her zamanki gibi 10.00'da çıkar
        ilk = 9 if f.exists() and json.loads(f.read_text("utf-8")).get("saat") == 9 else 10
        if 8 <= saat < ilk and os.environ.get("BEKLET") and f.exists() and json.loads(f.read_text("utf-8")).get("onay") is True:
            kalan = (an.replace(hour=ilk, minute=0, second=5, microsecond=0) - an).total_seconds()
            print(f"Onaylı. Saat {ilk}.00 bekleniyor ({int(kalan // 60)} dakika).", flush=True)
            time.sleep(max(0, float(os.environ.get("KALAN") or kalan))); saat = ilk
            git("pull", "--rebase", "origin", "main")  # beklerken onay geri alınmış ya da içerik değişmiş olabilir
        if not ilk <= saat < 22: return f"Paylaşım saati değil ({ilk}.00-22.00)."
    if not f.exists(): return "Gönderi yok."
    v = json.loads(f.read_text("utf-8"))
    if v.get("onay") is not True: return "Onay bekleniyor."
    if kilit.exists(): return "Zaten paylaşıldı ya da denendi."
    u, ac = v["gorseller"], v["aciklama"]
    if v["tarih"] != t: raise Dur("Gönderi tarihi bugün değil")
    if len(u) != adet or any(not x.startswith(f"{HAM}{ad}/{i:02d}.jpg?v=") for i, x in enumerate(u, 1)): raise Dur("Görsel adresleri hatalı")
    if not ac.strip() or len(ac) > 2200 or len(re.findall(r"#\w+", ac)) != 5: raise Dur("Açıklama ya da hashtag hatalı")
    ben = hesap()
    duz = lambda s: " ".join(str(s or "").split())
    m = ig(f"{ben}/media?fields=id,caption&limit=25").get("data")
    if not isinstance(m, list): raise Dur("Son paylaşımlar okunamadı")
    if any(duz(x.get("caption")) == duz(ac) for x in m): return "Aynı gönderi Instagram'da zaten var."
    if adet == 1:
        kap = ig(f"{ben}/media", image_url=u[0], caption=ac)["id"]
    else:
        ids = [ig(f"{ben}/media", image_url=x, is_carousel_item="true")["id"] for x in u]
        for i in ids: hazir(i)
        kap = ig(f"{ben}/media", media_type="CAROUSEL", children=",".join(ids), caption=ac)["id"]
    hazir(kap)
    kaydet(kilit, {"durum": "basladi", "zaman": an.isoformat(timespec="seconds")}, f"{ad} yayın başladı")  # kilit: önce kaydet, sonra yayınla
    p = ig(f"{ben}/media_publish", creation_id=kap)["id"]
    try: kaydet(kilit, {"durum": "yayinlandi", "gonderi": p, "zaman": an.isoformat(timespec="seconds")}, f"{ad} yayınlandı")
    except Dur as e: print("Uyarı: kayıt güncellenemedi:", e)
    return "Paylaşıldı."

if __name__ == "__main__":
    try: main()
    except Exception as e:
        ms = str(e) if isinstance(e, Dur) else type(e).__name__
        print("HATA:", ms)
        if os.environ.get("HATA_DOSYASI"): pathlib.Path(os.environ["HATA_DOSYASI"]).write_text(ms, "utf-8")
        sys.exit(1)
