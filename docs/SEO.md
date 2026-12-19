# SEO / AEO / GEO — durum ve yapılacaklar

Son güncelleme: 19.12.2026. Canlı site: https://elbrus-fl.com

## Hedef aramalar ve sayfalar

| Konu | Türkçe sayfa | Rusça sayfa |
|---|---|---|
| Türkiye fulfillment, depo hizmetleri | [tr/](https://elbrus-fl.com/tr/) | [ru/](https://elbrus-fl.com/ru/) |
| E-ticaret fulfillment hizmetleri | [hizmetler](https://elbrus-fl.com/tr/hizmetler.html) | [uslugi](https://elbrus-fl.com/ru/uslugi.html) |
| Trendyol fulfillment | [trendyol-fulfillment](https://elbrus-fl.com/tr/trendyol-fulfillment.html) | [fulfilment-trendyol](https://elbrus-fl.com/ru/fulfilment-trendyol.html) |
| Pazaryerleri için ürün paketleme | [pazaryeri-paketleme](https://elbrus-fl.com/tr/pazaryeri-paketleme.html) | [upakovka-dlya-marketpleysov](https://elbrus-fl.com/ru/upakovka-dlya-marketpleysov.html) |
| Rusya ve BDT'den Türkiye'de satış | [rusya-bdt-saticilari](https://elbrus-fl.com/tr/rusya-bdt-saticilari.html) | [prodazhi-v-turtsii](https://elbrus-fl.com/ru/prodazhi-v-turtsii.html) |
| Fulfillment nedir (bilgi) | [fulfillment-nedir](https://elbrus-fl.com/tr/fulfillment-nedir.html) | [chto-takoe-fulfilment](https://elbrus-fl.com/ru/chto-takoe-fulfilment.html) |
| Mersin fulfillment deposu | [mersin-fulfillment-deposu](https://elbrus-fl.com/tr/mersin-fulfillment-deposu.html) | [fulfilment-mersin](https://elbrus-fl.com/ru/fulfilment-mersin.html) |
| Fulfillment maliyeti, desi hesaplama | [fulfillment-maliyeti-hesaplama](https://elbrus-fl.com/tr/fulfillment-maliyeti-hesaplama.html) | [raschet-stoimosti-fulfilmenta](https://elbrus-fl.com/ru/raschet-stoimosti-fulfilmenta.html) |

Son üç konu bilgi sayfasıdır: menüde ve ana sayfada yer almaz, diğer sayfaların en alt satırından bağlantı alır.

Arama hacimleri ölçülmedi. Öncelikleri Search Console ve Yandex verisi gelince gözden geçirin.

## Yapılanlar

- **SEO:** 30 sayfada benzersiz başlık ve açıklama, canonical, TR/RU hreflang eşleri, `sitemap.xml`, `robots.txt`, sayfalar arası bağlantılar.
- **AEO:** Üç yeni konu sayfası soru ve doğrudan cevapla başlıyor, sonunda sık sorulan sorular var (`FAQPage`).
- **GEO:** `llms.txt`, yapay zekâ botlarına açık `robots.txt`, birbirine bağlı yapılandırılmış veri (`LocalBusiness`, `WebSite`, `Service`, `BreadcrumbList`, `OfferCatalog`).
- **Teknik:** Yazı tipleri sitenin kendisinden yüklenir. `lastmod` yalnızca metni değişen sayfada güncellenir (`_src/lastmod.json`). `llms-full.txt` ve `favicon.ico` eklendi.

## Yapılacaklar

- [ ] Yeni sayfaların metinlerine müşteri onayı (özellikle Rusça); bilgi sayfaları dahil
- [x] Google Search Console: alan adı DNS ile doğrulandı, site haritası gönderildi (16.12.2026). Kalan: müşteriyi sahip olarak ekle
- [x] Yandex Webmaster: doğrulandı, site haritası gönderildi (16.12.2026)
- [x] Bing Webmaster Tools: doğrulandı, site haritası gönderildi (16.12.2026)
- [ ] Google İşletme Profili aç. Ardından `content/iletisim.json` içindeki `map_query` ve `map_link` değerlerini ELBRUS kaydıyla değiştir; şu an haritada başka bir işletmenin adı aranıyor
- [ ] PageSpeed Insights ile mobil hız ölçümü
- [ ] Rich Results Test ile yapılandırılmış veri kontrolü
- [ ] İndekslenen sayfalar ve ilk sıralamalar için başlangıç raporu
- [ ] IndexNow: site yayına çıktıktan sonra `python _src/indexnow.py` çalıştır
- [ ] Yeni içerik konuları: Search Console ve Yandex'teki sorgulara göre seç

## Nerede ne değişir?

| Değişiklik | Dosya |
|---|---|
| Sayfa başlığı, açıklama, H1 | `_src/build.py` → `SITE` |
| Üç konu sayfasının metni ve soruları | `_src/landing.json` (panelden düzenlenmez) |
| Bilgi sayfalarının metni | `_src/guides.json` (panelden düzenlenmez) |
| Yapılandırılmış veri, sitemap, robots, llms.txt | `_src/seo.py` |
| Genel sorular, fiyatlar, iletişim | `content/*.json` veya `/panel` |
| Çalışma saatleri ve açık adres (açıklamalar ve yapılandırılmış veri dahil) | `content/iletisim.json` veya `/panel`; posta kodu `_src/seo.py` içinde |

Yeni konu sayfası: `_src/landing.json` içine TR ve RU metni, `_src/build.py` içinde `TARGETS`, `files` ve `pages` kayıtları. Menü altı bağlantıları `_src/{tr,ru}/footer.html` içinde.

Derleme ve önizleme komutları [README](../README.md#geliştirme) içinde. `dist/` elle düzenlenmez. `main` dalına giren her değişiklik canlıya çıkar; önce dal ve PR açın.

## İçerik kuralları

- Ana sayfanın ve mevcut sayfaların metni sabittir. Yeni metin gerekiyorsa bilgi sayfası olarak eklenir.
- Yalnızca müşterinin onayladığı bilgi yazılır. Sıralama garantisi verilmez.
- "Rusça hizmet veren tek/ilk firma" yazılmaz; Rusça hizmet sunan başka firmalar var.
- Trendyol'da satış için şirket gerekmediği yazılmaz. Sayfadaki bilginin kaynağı [Trendyol satıcı bilgi merkezi](https://akademi.trendyol.com/satici-bilgi-merkezi/detay/trendyol-saticisi-olmak-icin-gerekenler).
- TR ve RU sayfalar birlikte güncellenir.
- Bu repo herkese açıktır: müşteri yazışması, teklif, şifre veya anahtar eklenmez.
