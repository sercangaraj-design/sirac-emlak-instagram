# Sıraç Emlak • Instagram günlük paylaşım
- `gunler/<tarih>/`: o günün 7 görseli, içeriği ve `gonderi.json` (onay durumu)
- `fotograflar/`: görsellerde kullanılacak fotoğraflar
- `sablon/uret.py`: görselleri üretir, `sablon/yayinla.py`: onaylı gönderiyi bir kez paylaşır
- Instagram anahtarı yalnızca GitHub Secrets içindeki `IG_TOKEN` kaydında durur, dosyalara yazılmaz
