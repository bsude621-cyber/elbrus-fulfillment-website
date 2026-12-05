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

## Düzenleme

`tr/*.html` ve `ru/*.html` dosyaları **elle düzenlenmez**; `_src/` içindeki parçalardan üretilir:

- `_src/{tr,ru}/header.html`, `footer.html` — tüm sayfalarda ortak üst menü ve alt bilgi
- `_src/{tr,ru}/sections/*.html` — sayfa bölümleri
- `_src/prices.json` — fiyat listesi (Tarifeler sayfası)
- `_src/build.py` — hangi sayfada hangi bölümlerin olduğu, başlıklar ve açıklamalar

Değişiklikten sonra:

```
python _src/build.py
```

Yerelde önizleme: `python -m http.server 5500`

Eksik bilgiler kodda `TODO` yorumlarıyla işaretlidir (telefon/WhatsApp, Telegram, Instagram, form servisi).
