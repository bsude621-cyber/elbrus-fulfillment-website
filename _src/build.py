"""
ELBRUS site builder.

Edit the partials in _src/, then run:   python _src/build.py
It writes the finished pages to tr/ and ru/. Do not edit tr/*.html or ru/*.html by hand.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
DOMAIN = 'https://elbrusfl.com'

# Page keys are shared; each language gives its own file name and texts.
PAGES = ['index', 'services', 'process', 'audience', 'about', 'pricing', 'faq', 'contact', 'legal']

SITE = {
    'tr': {
        'locale': 'tr_TR', 'skip': 'İçeriğe geç', 'home': 'Ana sayfa', 'crumbs': 'Sayfa konumu',
        'files': {'index': 'index', 'services': 'hizmetler', 'process': 'nasil-calisir', 'audience': 'kimler-icin',
                  'about': 'hakkimizda', 'pricing': 'tarifeler', 'faq': 'sss', 'contact': 'iletisim', 'legal': 'kvkk'},
        # old in-page anchors -> page links
        'anchors': {'top': 'index', 'hizmetler': 'services', 'nasil-calisir': 'process', 'kimler-icin': 'audience',
                    'neden-elbrus': 'about', 'tarifeler': 'pricing', 'sss': 'faq', 'iletisim': 'contact',
                    'teklif': ('contact', 'teklif')},
        'pages': {
            'index': dict(title="ELBRUS Fulfillment & Logistics — Türkiye'de Fulfillment ve Depolama",
                          desc="Trendyol, Hepsiburada, Amazon satıcıları ve uluslararası markalar için Mersin'de ürün kabulü, depolama, sipariş işleme, paketleme ve aynı gün kargo.",
                          sections=['hero', 'facts', 'services', 'why', 'cta'], jsonld=True),
            'services': dict(h1='Hizmetlerimiz', lead='Ürün kabulünden kargoya teslimata kadar tüm fulfillment hizmetleri tek çatı altında.',
                             sections=['services', 'cta']),
            'process': dict(h1='Nasıl Çalışır?', lead='Altı adımda basit ve şeffaf bir iş birliği: ürünleriniz depomuza gelir, siparişleriniz aynı gün kargoya çıkar.',
                            sections=['process', 'cta']),
            'audience': dict(h1='Kimler İçin Çalışıyoruz?', lead='Pazaryeri satıcılarından uluslararası markalara, farklı iş modellerine özel lojistik çözümler.',
                             sections=['audience', 'cta']),
            'about': dict(h1='Hakkımızda', lead='Silifke, Mersin merkezli fulfillment ve lojistik şirketi. Türkçe ve Rusça hizmet veriyoruz.',
                          sections=['about', 'why', 'facts', 'cta']),
            'pricing': dict(h1='Tarifeler', lead='Şeffaf fiyat listesi: yalnızca kullandığınız hizmet kadar ödersiniz.',
                            sections=['pricelist', 'pricing', 'cta']),
            'faq': dict(h1='Sıkça Sorulan Sorular', lead='Çalışma koşulları, kargo, iadeler ve fiyatlandırma hakkında merak edilenler.',
                        sections=['faq', 'cta']),
            'contact': dict(h1='İletişim', lead='Fiyat teklifi alın veya bize doğrudan ulaşın. Türkçe ve Rusça yanıt veriyoruz.',
                            sections=['contact'], jsonld=True),
            'legal': dict(title='KVKK Aydınlatma Metni ve Gizlilik Politikası — ELBRUS Fulfillment & Logistics',
                          desc='ELBRUS Organizasyon ve Ticaret Ltd. Şti. kişisel verilerin korunması aydınlatma metni, gizlilik ve çerez politikası.',
                          sections=['legal']),
        },
    },
    'ru': {
        'locale': 'ru_RU', 'skip': 'Перейти к содержанию', 'home': 'Главная', 'crumbs': 'Навигационная цепочка',
        'files': {'index': 'index', 'services': 'uslugi', 'process': 'kak-eto-rabotaet', 'audience': 'dlya-kogo',
                  'about': 'o-kompanii', 'pricing': 'tarify', 'faq': 'faq', 'contact': 'kontakty', 'legal': 'privacy'},
        'anchors': {'top': 'index', 'uslugi': 'services', 'kak-eto-rabotaet': 'process', 'dlya-kogo': 'audience',
                    'o-kompanii': 'about', 'tarify': 'pricing', 'faq': 'faq', 'kontakty': 'contact',
                    'raschet': ('contact', 'raschet')},
        'pages': {
            'index': dict(title='ELBRUS Fulfillment & Logistics — фулфилмент и склад в Турции',
                          desc='Приёмка, хранение, обработка заказов, упаковка и отгрузка в тот же день для продавцов Trendyol, Hepsiburada, Amazon и международных брендов. Склад в Мерсине, Турция.',
                          sections=['hero', 'facts', 'services', 'why', 'cta'], jsonld=True),
            'services': dict(h1='Наши услуги', lead='Все услуги фулфилмента — от приёмки товара до передачи в карго — в одних руках.',
                             sections=['services', 'cta']),
            'process': dict(h1='Как это работает?', lead='Шесть простых и прозрачных шагов: товар поступает на склад, заказы уходят в карго в тот же день.',
                            sections=['process', 'cta']),
            'audience': dict(h1='Для кого мы работаем?', lead='От продавцов маркетплейсов до международных брендов — логистика под ваш бизнес.',
                             sections=['audience', 'cta']),
            'about': dict(h1='О компании', lead='Фулфилмент и логистика в Силифке (Мерсин). Работаем на русском и турецком.',
                          sections=['about', 'why', 'facts', 'cta']),
            'pricing': dict(h1='Тарифы', lead='Прозрачный прайс-лист: вы платите только за те услуги, которыми пользуетесь.',
                            sections=['pricelist', 'pricing', 'cta']),
            'faq': dict(h1='Частые вопросы', lead='Условия работы, доставка, возвраты и стоимость — ответы на популярные вопросы.',
                        sections=['faq', 'cta']),
            'contact': dict(h1='Контакты', lead='Получите расчёт стоимости или свяжитесь с нами напрямую. Отвечаем на русском и турецком.',
                            sections=['contact'], jsonld=True),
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
  <div class="page-hero-bg" aria-hidden="true"><img src="../assets/img/hero-sm.webp" alt="" fetchpriority="high"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{SITE[lang]['crumbs']}"><a href="index.html">{SITE[lang]['home']}</a><span aria-hidden="true">/</span><span aria-current="page">{html.escape(p['h1'])}</span></nav>
    <h1>{html.escape(p['h1'])}</h1>
    <p class="page-lead">{html.escape(p['lead'])}</p>
  </div>
</section>'''


def pricelist(lang):
    d = json.load(open(os.path.join(SRC, 'prices.json'), encoding='utf-8'))[lang]
    contact = fname(lang, 'contact') + ('#teklif' if lang == 'tr' else '#raschet')
    out = [f'''<section class="section" id="fiyat-listesi">
  <div class="container">
    <div class="section-head">
      <div class="reveal">
        <span class="kicker">{d['kicker']}</span>
        <h2>{d['title']}</h2>
      </div>
      <p class="section-sub reveal reveal-d1">{d['sub']}</p>
    </div>
    <div class="pricelist">''']
    h = d['head']
    for g in d['groups']:
        note = f'<span class="pl-note">{g["note"]}</span>' if g.get('note') else ''
        out.append(f'''      <div class="pl-group reveal">
        <div class="pl-head"><span class="pl-ic"><svg class="icon"><use href="#{g['icon']}"/></svg></span><h3>{g['title']}</h3>{note}</div>
        <table class="pl-table">
          <thead><tr><th scope="col">{h[0]}</th><th scope="col">{h[1]}</th><th scope="col">{h[2]}</th><th scope="col">{h[3]}</th></tr></thead>
          <tbody>''')
        for r in g['rows']:
            name, desc, price, unit = r[:4]
            free = len(r) > 4 and r[4] == 'free'
            price_html = f'<span class="badge">{price}</span>' if free else price
            out.append(f'            <tr><th scope="row">{name}</th><td class="pl-desc">{desc}</td><td class="pl-price">{price_html}</td><td class="pl-unit">{unit}</td></tr>')
        out.append('          </tbody>\n        </table>\n      </div>')
    notes = '\n'.join(f'        <li>{n}</li>' for n in d['notes'])
    out.append(f'''    </div>
    <div class="pl-foot reveal">
      <ul class="pl-notes">
{notes}
      </ul>
      <a class="btn btn-primary" href="{contact}">{d['cta']} <svg class="icon"><use href="#i-arrow"/></svg></a>
    </div>
  </div>
</section>''')
    return '\n'.join(out)


def head(lang, key):
    p = SITE[lang]['pages'][key]
    title = p.get('title') or f"{p['h1']} — ELBRUS Fulfillment & Logistics"
    desc = p.get('desc') or p['lead']
    f = fname(lang, key)
    url = lambda l: f"{DOMAIN}/{l}/{'' if fname(l, key) == 'index.html' else fname(l, key)}"
    jsonld = ('\n  ' + read(lang, 'jsonld.html')) if p.get('jsonld') else ''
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
  <meta property="og:image" content="{DOMAIN}/assets/img/logo-round.png">
  <meta property="og:locale" content="{SITE[lang]['locale']}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <link rel="icon" href="../assets/img/favicon.png" type="image/png">
  <link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../assets/css/style.css">{jsonld}
</head>'''


def build_page(lang, key):
    p = SITE[lang]['pages'][key]
    parts = []
    if key not in ('index', 'legal'):
        parts.append(page_hero(lang, key))
    for s in p['sections']:
        parts.append(pricelist(lang) if s == 'pricelist' else read(lang, 'sections', s + '.html'))
    body = '\n\n'.join(parts)
    header = mark_nav(rewrite_links(read(lang, 'header.html'), lang), lang, key)
    footer = rewrite_links(read(lang, 'footer.html'), lang)
    body = rewrite_links(body, lang)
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
    out = os.path.join(ROOT, lang, fname(lang, key))
    open(out, 'w', encoding='utf-8', newline='\n').write(doc)
    return out


if __name__ == '__main__':
    for lang in SITE:
        for key in PAGES:
            print('built', os.path.relpath(build_page(lang, key), ROOT))
