# ELBRUS Fulfillment & Logistics — web sitesi

Statik site (HTML/CSS/JS). Türkçe sayfalar `tr/`, Rusça sayfalar `ru/` altında; kök `index.html` tarayıcı diline göre yönlendirir.

**SEO / AEO / GEO durumu ve yapılacaklar:** [docs/SEO.md](docs/SEO.md)

## Sayfalar

| TR | RU |
|---|---|
| index.html (Ana sayfa) | index.html |
| hizmetler.html | uslugi.html |
| nasil-calisir.html | kak-eto-rabotaet.html |
| trendyol-fulfillment.html | fulfilment-trendyol.html |
| pazaryeri-paketleme.html | upakovka-dlya-marketpleysov.html |
| rusya-bdt-saticilari.html | prodazhi-v-turtsii.html |
| fulfillment-nedir.html | chto-takoe-fulfilment.html |
| mersin-fulfillment-deposu.html | fulfilment-mersin.html |
| fulfillment-maliyeti-hesaplama.html | raschet-stoimosti-fulfilmenta.html |
| kimler-icin.html | dlya-kogo.html |
| hakkimizda.html | o-kompanii.html |
| tarifeler.html | tarify.html |
| sss.html | faq.html |
| iletisim.html | kontakty.html |
| kvkk.html | privacy.html |

## İçerik düzenleme (panel)

Sık değişen bilgiler `content/*.json` dosyalarındadır ve **/panel** adresindeki kendi yönetim panelimizden düzenlenir.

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

Nasıl çalışır:

- `panel/` — arayüz (giriş, şifremi unuttum, şifre belirleme, içerik formları). Hangi alanların düzenlenebildiği `panel/schema.js` içindedir.
- `api/` — Vercel sunucu fonksiyonları: `login`, `logout`, `me`, `forgot`, `reset`, `content`, `upload`, `status`.
- "Kaydet ve yayınla" → GitHub'a commit → Vercel siteyi `python3 _src/build.py` ile yeniden üretir (1–2 dk).
- Şifre özetleri, hatalı giriş kilitleri ve şifre sıfırlama kodları GitHub repo değişkeni `PANEL_STATE` içinde tutulur (ayrı veritabanı yok).
- 3 hatalı girişte (e-posta ve IP bazında) 10 dakika kilit. Şifre sıfırlama bağlantısı 1 saat geçerli, tek kullanımlık.

Vercel ortam değişkenleri:

| Değişken | Açıklama |
|---|---|
| `GITHUB_TOKEN` | Sadece bu repo için fine-grained token: **Contents** ve **Variables** → Read and write |
| `SESSION_SECRET` | İsteğe bağlı. Verilmezse oturum anahtarı `GITHUB_TOKEN`'dan türetilir |
| `PANEL_EMAILS` | Panele girebilecek e-postalar, virgülle ayrılmış |
| `SMTP_USER`, `SMTP_PASS` | Şifre sıfırlama e-postasını gönderen Gmail adresi ve uygulama şifresi. `SMTP_HOST` (varsayılan smtp.gmail.com), `SMTP_PORT` (465), `MAIL_FROM` isteğe bağlı |
| `SITE_URL` | (isteğe bağlı) Sıfırlama bağlantısındaki site adresi; varsayılan https://elbrus-fl.com |

Yeni kullanıcı eklemek: e-postasını `PANEL_EMAILS`'e ekleyin; kişi panelde "Şifremi unuttum / ilk kez şifre oluştur" ile kendi şifresini belirler.

## Geliştirme

- Sayfa düzeni: `_src/{tr,ru}/header.html`, `footer.html`, `sections/*.html` (içerik `{{ dosya.alan }}` şablonlarıyla gelir)
- Sayfa listesi, başlıklar, açıklamalar: `_src/build.py`
- Trendyol, paketleme ve Rusya/BDT sayfalarının metinleri: `_src/landing.json` (şablon: `_src/landing_render.py`). Örnek fiyat hesabı `content/fiyatlar.json` üzerinden otomatik hesaplanır
- Bilgi sayfalarının metinleri: `_src/guides.json`. Metin değiştirince commit öncesi `python _src/build.py --stamp` çalıştırın (sitemap tarihleri)
- İçerik şablon motoru: `_src/content_render.py`

Yerelde:

```
python _src/build.py                 # dist/ üretir
python -m http.server 5500 -d dist   # önizleme
```
