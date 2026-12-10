# ELBRUS Fulfillment & Logistics — web sitesi

Statik site (HTML/CSS/JS). Türkçe sayfalar `tr/`, Rusça sayfalar `ru/` altında; kök `index.html` tarayıcı diline göre yönlendirir.

## Sayfalar

| TR | RU |
|---|---|
| index.html (Ana sayfa) | index.html |
| hizmetler.html | uslugi.html |
| nasil-calisir.html | kak-eto-rabotaet.html |
| kimler-icin.html | dlya-kogo.html |
| hakkimizda.html | o-kompanii.html |
| tarifeler.html | tarify.html |
| sss.html | faq.html |
| iletisim.html | kontakty.html |
| kvkk.html | privacy.html |

## İçerik düzenleme (panel)

Sık değişen bilgiler `content/*.json` dosyalarındadır ve **/admin** panelinden düzenlenir (Decap CMS):

| Dosya | İçerik |
|---|---|
| `content/iletisim.json` | telefon, WhatsApp, Telegram, Instagram, e-posta, adres, çalışma saatleri, harita |
| `content/fiyatlar.json` | Tarifeler sayfasındaki fiyat listesi |
| `content/sss.json` | Sıkça sorulan sorular |
| `content/anasayfa.json` | Ana sayfa giriş bölümü metinleri ve görseli |
| `content/rakamlar.json` | Bilgi şeridi (aynı gün kargo, 500+ sipariş, 120 m² …) |
| `content/hizmetler.json` | Hizmet kartları |
| `content/kimler-icin.json` | Kimler İçin kartları ve görselleri |
| `content/hakkimizda.json` | Hakkımızda metni |

Panelde "Yayınla" → GitHub'a commit → Vercel `python3 _src/build.py` ile siteyi `dist/` klasörüne üretir ve yayınlar (1–2 dk).

Panel girişi DecapBridge ile yapılır: `admin/config.yml` içindeki `backend` bloğu DecapBridge'in verdiği değerlerle doldurulmalıdır.

## Geliştirme

- Sayfa düzeni: `_src/{tr,ru}/header.html`, `footer.html`, `sections/*.html` (içerik `{{ dosya.alan }}` şablonlarıyla gelir)
- Sayfa listesi, başlıklar, açıklamalar: `_src/build.py`
- İçerik şablon motoru: `_src/content_render.py`

Yerelde:

```
python _src/build.py                 # dist/ üretir
python -m http.server 5500 -d dist   # önizleme
npx decap-server                     # paneli yerelde test etmek için (localhost:5500/admin)
```
