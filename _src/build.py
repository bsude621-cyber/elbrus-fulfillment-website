"""
ELBRUS site builder.

Texts that change (contacts, prices, FAQ, cards...) live in content/*.json and are edited
from the /admin panel. Layout lives in the partials under _src/.
Run:   python _src/build.py   ->  writes the finished site to dist/ (Vercel runs this on every push).
"""
import html, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content_render as cr
import landing_render as landing
import dates
import seo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
DIST = os.path.join(ROOT, 'dist')
CONTENT = os.path.join(ROOT, 'content')
DOMAIN = 'https://elbrus-fl.com'

# Page keys are shared; each language gives its own file name and texts.
TARGETS = ['trendyol', 'packing', 'cis']  # search-topic pages; texts live in _src/landing.json
GUIDES = ['whatis', 'mersin', 'cost']  # low-key info pages (texts in _src/guides.json), linked only from the bottom line of the footer
PAGES = ['index', 'services', *TARGETS, *GUIDES, 'process', 'audience', 'about', 'pricing', 'faq', 'contact', 'legal']

SITE = {
    'tr': {
        'locale': 'tr_TR', 'skip': 'İçeriğe geç', 'home': 'Ana sayfa', 'crumbs': 'Sayfa konumu',
        'files': {'index': 'index', 'services': 'hizmetler', 'process': 'nasil-calisir', 'audience': 'kimler-icin',
                  'about': 'hakkimizda', 'pricing': 'tarifeler', 'faq': 'sss', 'contact': 'iletisim', 'legal': 'kvkk',
                  'trendyol': 'trendyol-fulfillment', 'packing': 'pazaryeri-paketleme', 'cis': 'rusya-bdt-saticilari',
                  'whatis': 'fulfillment-nedir', 'mersin': 'mersin-fulfillment-deposu', 'cost': 'fulfillment-maliyeti-hesaplama'},
        # old in-page anchors -> page links
        'anchors': {'top': 'index', 'hizmetler': 'services', 'nasil-calisir': 'process', 'kimler-icin': 'audience',
                    'neden-elbrus': 'about', 'tarifeler': 'pricing', 'sss': 'faq', 'iletisim': 'contact',
                    'teklif': ('contact', 'teklif')},
        'pages': {
            'index': dict(title="Türkiye Fulfillment ve Depo Hizmetleri | ELBRUS",
                          desc="Trendyol, Hepsiburada, Amazon satıcıları için depolama, paketleme ve aynı gün kargo. Mersin'den Türkiye geneline, Türkçe ve Rusça fulfillment.",
                          sections=['hero', 'facts', 'services', 'related', 'why', 'cta']),
            'services': dict(title="E-ticaret Fulfillment Hizmetleri: Depo ve Paketleme | ELBRUS", desc="Mersin'deki depomuzda ürün kabulü, depolama, sipariş işleme, paketleme, iade yönetimi ve pazaryeri entegrasyonu. 14:00'e kadar gelen siparişler aynı gün kargoda.", h1='E-ticaret Fulfillment Hizmetleri', lead='Ürün kabulünden kargoya teslimata kadar tüm fulfillment hizmetleri tek çatı altında.',
                             sections=['services', 'related', 'cta']),
            'process': dict(title="Fulfillment Nasıl Çalışır? 6 Adımda Süreç | ELBRUS", desc="Ürünleriniz Silifke'deki depomuza gelir, stoğa alınır, siparişler paketlenip aynı gün kargoya verilir. ELBRUS ile fulfillment sürecinin 6 adımı.", h1='Fulfillment Nasıl Çalışır?', lead='Altı adımda basit ve şeffaf bir iş birliği: ürünleriniz depomuza gelir, siparişleriniz aynı gün kargoya çıkar.',
                            sections=['process', 'cta']),
            'audience': dict(title="Pazaryeri Satıcıları ve Markalar İçin Fulfillment | ELBRUS", desc="Trendyol, Hepsiburada ve Amazon satıcıları, e-ticaret siteleri ve Türkiye'ye açılan uluslararası markalar için depolama ve sipariş karşılama.", h1='Kimler İçin Çalışıyoruz?', lead='Pazaryeri satıcılarından uluslararası markalara, farklı iş modellerine özel lojistik çözümler.',
                             sections=['audience', 'cta']),
            'about': dict(title="Hakkımızda — Silifke, Mersin Fulfillment Şirketi | ELBRUS", desc="ELBRUS Organizasyon ve Ticaret Ltd. Şti.: Silifke, Mersin'de 120 m² depo, günde 500+ sipariş kapasitesi, Türkçe ve Rusça tek muhatap.", h1='Hakkımızda', lead='Silifke, Mersin merkezli fulfillment ve lojistik şirketi. Türkçe ve Rusça hizmet veriyoruz.',
                          sections=['about', 'why', 'facts', 'cta']),
            'pricing': dict(title="Fulfillment Fiyat Listesi: Depolama, Paketleme, Kargo | ELBRUS", desc="ELBRUS fulfillment tarifeleri: ürün kabulü, depolama, sipariş toplama, paketleme ve ek hizmet ücretleri. Minimum sipariş şartı yok, yalnızca kullandığınız kadar ödeyin.", h1='Fulfillment Tarifeleri', lead='Şeffaf fiyat listesi: yalnızca kullandığınız hizmet kadar ödersiniz.',
                            sections=['pricelist', 'pricing', 'cta']),
            'faq': dict(title="Fulfillment Hakkında Sıkça Sorulan Sorular | ELBRUS", desc="Kargo firmaları, aynı gün gönderim, iadeler, pazaryeri entegrasyonu ve fiyatlandırma: ELBRUS fulfillment hizmetleri hakkında merak edilenler.", h1='Sıkça Sorulan Sorular', lead='Çalışma koşulları, kargo, iadeler ve fiyatlandırma hakkında merak edilenler.',
                        sections=['faq', 'cta']),
            'contact': dict(title="İletişim ve Fiyat Teklifi — ELBRUS Fulfillment, Mersin", desc="Fiyat teklifi alın: telefon, WhatsApp ve Telegram {{ iletisim.phone }}. Silifke, Mersin. {{ iletisim.hours_weekday_tr }}, {{ iletisim.hours_saturday_tr }}. Türkçe ve Rusça.", h1='İletişim', lead='Fiyat teklifi alın veya bize doğrudan ulaşın. Türkçe ve Rusça yanıt veriyoruz.',
                            sections=['contact']),
            'trendyol': dict(title="Trendyol Fulfillment: Depolama, Paketleme, Kargo | ELBRUS", desc="Trendyol siparişlerinizi depolayalım, paketleyelim ve 14:00'e kadar gelenleri aynı gün kargoya verelim. Minimum sipariş yok, Türkçe ve Rusça destek.", h1='Trendyol Fulfillment Hizmeti', lead='Trendyol siparişlerinizi hazırlıyor, paketliyor ve kargoya teslim ediyoruz.',
                             icon='i-bag', card='Trendyol siparişlerinin hazırlanması, paketlenmesi ve kargoya teslimi.', sections=['landing', 'related', 'cta']),
            'packing': dict(title="Pazaryerleri İçin Ürün Paketleme Hizmeti | ELBRUS", desc="Trendyol, Hepsiburada ve Amazon siparişleri için toplama, paketleme ve kargoya teslim. Standart ambalaj fiyata dahil; hediye paketi ve broşür eklenebilir.", h1='Pazaryerleri İçin Ürün Paketleme', lead='Siparişiniz raftan toplanır, ürüne uygun paketlenir ve kargoya hazır hale gelir.',
                            icon='i-pack', card='Standart ambalajdan hediye paketine, sipariş paketleme seçenekleri.', sections=['landing', 'related', 'cta']),
            'cis': dict(title="Rusya ve BDT Satıcıları İçin Türkiye Fulfillment | ELBRUS", desc="Rusya ve BDT'den Türkiye pazarına açılan satıcılar için Rusça konuşan fulfillment ekibi: depolama, paketleme ve Türkiye geneline gönderim.", h1='Rusya ve BDT Satıcıları İçin Fulfillment', lead="Türkiye'de depo ve ekip kurmadan satış yapın, süreci Rusça yönetin.",
                        icon='i-globe', card='Türkiye pazarına açılan, Rusça konuşan satıcılar için depo ve operasyon.', sections=['landing', 'related', 'cta']),
            'whatis': dict(title="Fulfillment Nedir? Kapsamı ve Kendi Deponuzdan Farkı | ELBRUS", desc="Fulfillment nedir, hangi işleri kapsar, depo kiralamaktan farkı ne? Kendi deponuzla karşılaştırma tablosu ve sık sorulan sorular.", h1='Fulfillment Nedir?', lead='E-ticarette depolama, paketleme ve sevkiyatı devretmenin kısa açıklaması.',
                           sections=['landing', 'related', 'cta']),
            'mersin': dict(title="Mersin Fulfillment Deposu: Silifke'den Tüm Türkiye'ye | ELBRUS", desc="Mersin Silifke'deki fulfillment deposu: 120 m² alan, günde 500+ sipariş kapasitesi. Adres, çalışma saatleri ve ürünlerin depoya giriş adımları.", h1='Mersin Fulfillment Deposu', lead="Silifke'deki depomuza ürün gönderme, kabul ve sevkiyat bilgileri.",
                           sections=['landing', 'related', 'cta']),
            'cost': dict(title="Fulfillment Maliyeti ve Desi Hesaplama Örnekleri | ELBRUS", desc="Fulfillment maliyeti nasıl hesaplanır? Desi formülü, üç kutu ölçüsüyle örnek ve ayda 50 sipariş için kalem kalem maliyet tablosu.", h1='Fulfillment Maliyeti Nasıl Hesaplanır?', lead='Desi formülü ve güncel fiyat listemizle hazırlanmış örnekler.',
                         sections=['landing', 'related', 'cta']),
            'legal': dict(title='KVKK Aydınlatma Metni ve Gizlilik Politikası — ELBRUS Fulfillment & Logistics',
                          desc='ELBRUS Organizasyon ve Ticaret Ltd. Şti. kişisel verilerin korunması aydınlatma metni, gizlilik ve çerez politikası.',
                          sections=['legal']),
        },
    },
    'ru': {
        'locale': 'ru_RU', 'skip': 'Перейти к содержанию', 'home': 'Главная', 'crumbs': 'Навигационная цепочка',
        'files': {'index': 'index', 'services': 'uslugi', 'process': 'kak-eto-rabotaet', 'audience': 'dlya-kogo',
                  'about': 'o-kompanii', 'pricing': 'tarify', 'faq': 'faq', 'contact': 'kontakty', 'legal': 'privacy',
                  'trendyol': 'fulfilment-trendyol', 'packing': 'upakovka-dlya-marketpleysov', 'cis': 'prodazhi-v-turtsii',
                  'whatis': 'chto-takoe-fulfilment', 'mersin': 'fulfilment-mersin', 'cost': 'raschet-stoimosti-fulfilmenta'},
        'anchors': {'top': 'index', 'uslugi': 'services', 'kak-eto-rabotaet': 'process', 'dlya-kogo': 'audience',
                    'o-kompanii': 'about', 'tarify': 'pricing', 'faq': 'faq', 'kontakty': 'contact',
                    'raschet': ('contact', 'raschet')},
        'pages': {
            'index': dict(title='Фулфилмент в Турции для продавцов маркетплейсов | ELBRUS',
                          desc='Хранение, упаковка и отгрузка в тот же день для продавцов Trendyol, Hepsiburada и Amazon. Склад в Мерсине, отправка по всей Турции, команда говорит по-русски.',
                          sections=['hero', 'facts', 'services', 'related', 'why', 'cta']),
            'services': dict(title='Услуги фулфилмента в Турции: хранение, упаковка, отгрузка | ELBRUS', desc='Приёмка, хранение, обработка заказов, упаковка, возвраты и интеграция с маркетплейсами на складе в Мерсине. Заказы до 14:00 отгружаем в тот же день.', h1='Услуги фулфилмента в Турции', lead='Все услуги фулфилмента — от приёмки товара до передачи в карго — в одних руках.',
                             sections=['services', 'related', 'cta']),
            'process': dict(title='Как работает фулфилмент в Турции: 6 шагов | ELBRUS', desc='Товар поступает на наш склад в Силифке, принимается на учёт, заказы упаковываются и передаются в карго в тот же день. Шесть шагов работы с ELBRUS.', h1='Как работает фулфилмент?', lead='Шесть простых и прозрачных шагов: товар поступает на склад, заказы уходят в карго в тот же день.',
                            sections=['process', 'cta']),
            'audience': dict(title='Кому подходит фулфилмент в Турции | ELBRUS', desc='Хранение и обработка заказов для продавцов Trendyol, Hepsiburada, Amazon, интернет-магазинов и международных брендов, выходящих на рынок Турции.', h1='Для кого мы работаем?', lead='От продавцов маркетплейсов до международных брендов — логистика под ваш бизнес.',
                             sections=['audience', 'cta']),
            'about': dict(title='О компании ELBRUS — фулфилмент в Мерсине, Турция', desc='ELBRUS Organizasyon ve Ticaret Ltd. Şti.: склад 120 м² в Силифке (Мерсин), более 500 заказов в день, один менеджер на русском и турецком языках.', h1='О компании', lead='Фулфилмент и логистика в Силифке (Мерсин). Работаем на русском и турецком.',
                          sections=['about', 'why', 'facts', 'cta']),
            'pricing': dict(title='Тарифы на фулфилмент в Турции — прайс-лист | ELBRUS', desc='Стоимость приёмки, хранения, сборки заказов, упаковки и дополнительных услуг ELBRUS. Без минимального объёма — платите только за то, чем пользуетесь.', h1='Тарифы на фулфилмент', lead='Прозрачный прайс-лист: вы платите только за те услуги, которыми пользуетесь.',
                            sections=['pricelist', 'pricing', 'cta']),
            'faq': dict(title='Частые вопросы о фулфилменте в Турции | ELBRUS', desc='Службы доставки, отгрузка в тот же день, возвраты, интеграция с маркетплейсами и стоимость — ответы на частые вопросы о фулфилменте ELBRUS.', h1='Частые вопросы', lead='Условия работы, доставка, возвраты и стоимость — ответы на популярные вопросы.',
                        sections=['faq', 'cta']),
            'contact': dict(title='Контакты и расчёт стоимости — ELBRUS фулфилмент, Турция', desc='Получите расчёт: телефон, WhatsApp и Telegram {{ iletisim.phone }}. Силифке, Мерсин. {{ iletisim.hours_weekday_ru }}, {{ iletisim.hours_saturday_ru }}. Отвечаем на русском и турецком.', h1='Контакты', lead='Получите расчёт стоимости или свяжитесь с нами напрямую. Отвечаем на русском и турецком.',
                            sections=['contact']),
            'trendyol': dict(title='Фулфилмент для Trendyol: склад и упаковка в Турции | ELBRUS', desc='Храним товар, собираем и упаковываем заказы Trendyol. Заказы до 14:00 отгружаем в тот же день. Без минимального объёма, поддержка на русском языке.', h1='Фулфилмент для продавцов Trendyol', lead='Собираем, упаковываем и передаём в доставку заказы вашего магазина на Trendyol.',
                             icon='i-bag', card='Сборка, упаковка и отгрузка заказов вашего магазина на Trendyol.', sections=['landing', 'related', 'cta']),
            'packing': dict(title='Упаковка заказов для маркетплейсов в Турции | ELBRUS', desc='Сборка, упаковка и передача в карго заказов Trendyol, Hepsiburada и Amazon. Стандартная упаковка включена, подарочное оформление — по желанию.', h1='Упаковка заказов для маркетплейсов', lead='Собираем заказ со склада, упаковываем с учётом товара и готовим к отправке.',
                            icon='i-pack', card='От стандартной до подарочной: варианты упаковки ваших заказов.', sections=['landing', 'related', 'cta']),
            'cis': dict(title='Продажи в Турции из России и СНГ: фулфилмент | ELBRUS', desc='Фулфилмент в Турции для продавцов из России и СНГ: хранение, сборка, упаковка и отправка заказов по всей Турции. Команда говорит по-русски.', h1='Фулфилмент в Турции для продавцов из России и СНГ', lead='Продавайте в Турции без своего склада и штата, а общайтесь на русском.',
                        icon='i-globe', card='Склад и обработка заказов для тех, кто выходит на рынок Турции.', sections=['landing', 'related', 'cta']),
            'whatis': dict(title='Что такое фулфилмент простыми словами | ELBRUS', desc='Что такое фулфилмент, какие работы он включает и чем отличается от аренды склада. Таблица сравнения со своим складом и ответы на вопросы.', h1='Что такое фулфилмент?', lead='Коротко о том, как передать хранение, упаковку и отгрузку заказов.',
                           sections=['landing', 'related', 'cta']),
            'mersin': dict(title='Фулфилмент в Мерсине: склад в Силифке, Турция | ELBRUS', desc='Фулфилмент-склад в Силифке, провинция Мерсин: 120 м², более 500 заказов в день. Часы работы и порядок приёмки товара на склад.', h1='Фулфилмент-склад в Мерсине', lead='Как отправить товар на склад в Силифке, как проходят приёмка и отгрузка.',
                           sections=['landing', 'related', 'cta']),
            'cost': dict(title='Расчёт стоимости фулфилмента в Турции и desi | ELBRUS', desc='Как рассчитать стоимость фулфилмента: формула desi, примеры для трёх размеров коробок и подробный расчёт на 50 заказов в месяц.', h1='Как рассчитать стоимость фулфилмента?', lead='Формула desi и примеры по действующему прайс-листу.',
                         sections=['landing', 'related', 'cta']),
            'legal': dict(title='Политика конфиденциальности — ELBRUS Fulfillment & Logistics',
                          desc='Политика конфиденциальности и обработки персональных данных ELBRUS Organizasyon ve Ticaret Ltd. Şti.',
                          sections=['legal']),
        },
    },
}
NAV_ORDER = ['services', 'process', 'audience', 'about', 'pricing', 'faq', 'contact']


def read(*p):
    return open(os.path.join(SRC, *p), encoding='utf-8').read().rstrip('\n')


def fname(lang, key):
    return SITE[lang]['files'][key] + '.html'


def page_url(lang, key):
    return f"{DOMAIN}/{lang}/{'' if fname(lang, key) == 'index.html' else fname(lang, key)}"


def rewrite_links(text, lang):
    """Turn old one-page anchors (#hizmetler) into links to the new pages."""
    amap = SITE[lang]['anchors']

    def repl(m):
        a = m.group(1)
        if a.startswith('i-') or a == 'main':
            return m.group(0)
        if a not in amap:
            raise SystemExit(f'unknown anchor #{a} in {lang}')
        t = amap[a]
        if isinstance(t, tuple):
            return f'href="{fname(lang, t[0])}#{t[1]}"'
        return f'href="{fname(lang, t)}"'

    # <use href="#i-..."> icon references and the skip link (#main) are left alone
    return re.sub(r'href="#([^"]+)"', repl, text)


def lang_links(text, lang, key):
    other = 'ru' if lang == 'tr' else 'tr'
    mine, theirs = fname(lang, key), fname(other, key)
    text = text.replace(f'href="index.html" hreflang="{lang}"', f'href="{mine}" hreflang="{lang}"')
    text = text.replace(f'href="../{other}/index.html"', f'href="../{other}/{theirs}"')
    return text


def mark_nav(header, lang, key):
    if key not in NAV_ORDER:
        return header
    f = fname(lang, key)
    return header.replace(f'<li><a href="{f}">', f'<li><a href="{f}" aria-current="page">', 1)


def page_hero(lang, key):
    p = SITE[lang]['pages'][key]
    return f'''<section class="page-hero">
  <div class="page-hero-bg" aria-hidden="true"><img src="../assets/img/hero-sm.webp" alt="" width="960" height="536" fetchpriority="high"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{SITE[lang]['crumbs']}"><a href="index.html">{SITE[lang]['home']}</a><span aria-hidden="true">/</span><span aria-current="page">{html.escape(p['h1'])}</span></nav>
    <h1>{html.escape(p['h1'])}</h1>
    <p class="page-lead">{html.escape(p['lead'])}</p>
  </div>
</section>'''


def font_preload(lang):
    sub = 'cyrillic' if lang == 'ru' else 'latin'
    return '\n'.join(f'  <link rel="preload" href="../assets/fonts/{f}-{sub}.woff2" as="font" type="font/woff2" crossorigin>'
                     for f in ('manrope', 'unbounded'))


def guide_links(lang, key):
    """Small text links in the bottom line of the footer. The home page is left exactly as it is."""
    if key == 'index':
        return ''
    links = ''
    for k in GUIDES:
        current = ' aria-current="page"' if k == key else ''
        links += f'<a href="{fname(lang, k)}"{current}>{html.escape(SITE[lang]["pages"][k]["h1"])}</a>'
    label = 'Bilgi sayfaları' if lang == 'tr' else 'Справка'
    return f'<nav class="footer-guides" aria-label="{label}">{links}</nav>'


def head(lang, key):
    p = SITE[lang]['pages'][key]
    title = p.get('title') or f"{p['h1']} — ELBRUS Fulfillment & Logistics"
    desc = p.get('desc') or p['lead']
    url = lambda l: page_url(l, key)
    h1 = p.get('h1') or title.split(' — ')[0]
    jsonld = '\n  ' + seo.graph(DOMAIN, lang, key, url(lang), title, desc, SITE[lang]['home'], h1, SITE[lang]['files'],
                                 landing.DATA.get(key, {}).get(lang), guide=key in ('whatis', 'cost'), modified=dates.get(lang, key))
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title, quote=False)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="theme-color" content="#060908">
  <script>try{{var t=localStorage.getItem("elbrus-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t;}}catch(e){{}}</script>
  <link rel="canonical" href="{url(lang)}">
  <link rel="alternate" hreflang="tr" href="{url('tr')}">
  <link rel="alternate" hreflang="ru" href="{url('ru')}">
  <link rel="alternate" hreflang="x-default" href="{DOMAIN}/">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="ELBRUS Fulfillment &amp; Logistics">
  <meta property="og:url" content="{url(lang)}">
  <meta property="og:image" content="{DOMAIN}{seo.OG_IMAGE}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="ELBRUS Fulfillment &amp; Logistics">
  <meta property="og:locale" content="{SITE[lang]['locale']}">
  <meta property="og:locale:alternate" content="{SITE['ru' if lang == 'tr' else 'tr']['locale']}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="../assets/img/favicon.png" type="image/png">
  <link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
{font_preload(lang)}
  <link rel="stylesheet" href="../assets/css/style.css">{jsonld}
</head>'''


def build_page(lang, key):
    p = SITE[lang]['pages'][key]
    parts = []
    if key not in ('index', 'legal'):
        parts.append(page_hero(lang, key))
    for s in p['sections']:
        contact = fname(lang, 'contact') + ('#teklif' if lang == 'tr' else '#raschet')
        if s == 'pricelist':
            parts.append(cr.pricelist(lang, contact))
        elif s == 'landing':
            parts.append(landing.page(lang, key, fname(lang, 'pricing'), fname(lang, 'faq')))
        elif s == 'related':
            others = [(k, SITE[lang]['pages'][k]) for k in TARGETS if k != key]
            parts.append(landing.related(lang, [(q['icon'], q['h1'], q['card'], fname(lang, k)) for k, q in others]))
        else:
            parts.append(read(lang, 'sections', s + '.html'))
    body = '\n\n'.join(parts)
    header = mark_nav(rewrite_links(read(lang, 'header.html'), lang), lang, key)
    footer = rewrite_links(cr.render(read(lang, 'footer.html'), lang), lang)
    body = rewrite_links(cr.render(body, lang), lang)
    footer = footer.replace('<!--guides-->', guide_links(lang, key))
    dates.add(lang, key, p.get('title', '') + p.get('desc', '') + body)
    doc = f'''{head(lang, key)}
<body>
<a class="skip-link" href="#main">{SITE[lang]['skip']}</a>
{read('shared', 'sprite.html')}

{header}

<main id="main">

{body}

</main>

{footer}

<script src="../assets/js/main.js" defer></script>
</body>
</html>
'''
    doc = lang_links(doc, lang, key)
    out = os.path.join(DIST, lang, fname(lang, key))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write(doc)
    return out


def main():
    cr.load(CONTENT)
    for lang in SITE:  # descriptions may use {{ dosya.alan }}, e.g. the phone number
        for p in SITE[lang]['pages'].values():
            if 'desc' in p:
                p['desc'] = cr.render(p['desc'], lang)
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for item in ['assets', 'panel', 'index.html', 'favicon.ico']:
        src = os.path.join(ROOT, item)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(DIST, item))
        elif os.path.exists(src):
            shutil.copy2(src, DIST)
    built = [build_page(lang, key) for lang in SITE for key in PAGES]
    bad = [os.path.relpath(f, DIST) for f in built if '{{' in open(f, encoding='utf-8').read()]
    if bad:
        raise SystemExit('unrendered template tokens in: ' + ', '.join(bad))
    seo.write_files(DIST, DOMAIN, SITE, PAGES, page_url, landing.DATA)
    if '--stamp' in sys.argv:
        dates.save()
    print(f'built {len(built)} pages + robots.txt, sitemap.xml, llms.txt, 404.html into dist/')


if __name__ == '__main__':
    main()
