"""SEO output for the ELBRUS site: JSON-LD graph per page, robots.txt, sitemap.xml, llms.txt, 404 page.

Everything here is built from content/*.json and the page config in build.py, so edits made
in the panel flow into the structured data automatically. No facts are invented here.
"""
import html, json, os, re
import content_render as cr
import dates

OG_IMAGE = '/assets/img/og-card.jpg'  # 1200x630
GUIDES_PUBLISHED = '2026-12-16'
INDEXNOW_KEY = '355f961754e13b9f642f2a4f96e5c314'  # public by design: served as /<key>.txt, used by _src/indexnow.py


def _e164(phone):
    return '+' + ''.join(ch for ch in phone if ch.isdigit())


def business(domain, lang):
    c = cr.C['iletisim']
    hours = []
    for days, field in ((['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], 'hours_weekday_tr'), ('Saturday', 'hours_saturday_tr')):
        times = re.findall(r'\d{1,2}[:.]\d{2}', c.get(field, ''))  # panel text, e.g. "Hafta içi 08:00–19:00"
        if len(times) == 2:  # no two times (e.g. "Kapalı") -> that day is left out
            opens, closes = (t.replace('.', ':').zfill(5) for t in times)
            hours.append({'@type': 'OpeningHoursSpecification', 'dayOfWeek': days, 'opens': opens, 'closes': closes})
    services = [cr.lv(s, 'title', lang) for s in cr.C['hizmetler']['items']]
    return {
        '@type': 'LocalBusiness',
        '@id': f'{domain}/#business',
        'name': 'ELBRUS Fulfillment & Logistics',
        'legalName': 'ELBRUS Organizasyon ve Ticaret Limited Şirketi',
        'taxID': '3312453948',
        'url': f'{domain}/{lang}/',
        'logo': {'@type': 'ImageObject', 'url': f'{domain}/assets/img/logo-round.png'},
        'image': f'{domain}{OG_IMAGE}',
        'description': cr.lv(cr.C['anasayfa'], 'lead', lang),
        'telephone': _e164(c['phone']),
        'email': c['email'],
        'address': {'@type': 'PostalAddress', 'streetAddress': c['address_tr'].split(', Silifke')[0],
                    'postalCode': '33940', 'addressLocality': 'Silifke', 'addressRegion': 'Mersin', 'addressCountry': 'TR'},
        'hasMap': c.get('map_link', ''),
        'openingHoursSpecification': hours,
        'areaServed': [{'@type': 'Country', 'name': 'Türkiye'}, {'@type': 'Country', 'name': 'Russia'}],
        'availableLanguage': ['tr', 'ru'],
        'knowsLanguage': ['tr', 'ru'],
        'knowsAbout': services,
        'sameAs': [c['instagram'], c['telegram']],
        'contactPoint': {'@type': 'ContactPoint', 'telephone': _e164(c['phone']), 'contactType': 'customer service',
                         'availableLanguage': ['Turkish', 'Russian']},
    }


def graph(domain, lang, key, url, title, desc, home_name, h1, files, landing=None, guide=False, modified=None):
    """JSON-LD @graph for one page (business + website + webpage + page-specific entities)."""
    page_id = url + '#webpage'
    nodes = [
        business(domain, lang),
        {'@type': 'WebSite', '@id': f'{domain}/#website', 'url': f'{domain}/', 'name': 'ELBRUS Fulfillment & Logistics',
         'inLanguage': ['tr', 'ru'], 'publisher': {'@id': f'{domain}/#business'}},
    ]
    page = {'@type': 'WebPage', '@id': page_id, 'url': url, 'name': title, 'description': desc, 'inLanguage': lang,
            'isPartOf': {'@id': f'{domain}/#website'}, 'about': {'@id': f'{domain}/#business'},
            'primaryImageOfPage': {'@type': 'ImageObject', 'url': f'{domain}{OG_IMAGE}', 'width': 1200, 'height': 630}}
    if modified:
        page['dateModified'] = modified
    if key == 'faq':
        page['@type'] = ['WebPage', 'FAQPage']
        page['mainEntity'] = [{'@type': 'Question', 'name': cr.lv(q, 'q', lang),
                               'acceptedAnswer': {'@type': 'Answer', 'text': cr.lv(q, 'a', lang)}}
                              for q in cr.C['sss']['items']]
    if key == 'contact':
        page['@type'] = ['WebPage', 'ContactPage']
    if key == 'about':
        page['@type'] = ['WebPage', 'AboutPage']
    if key != 'index':
        page['breadcrumb'] = {'@id': url + '#breadcrumb'}
        nodes.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': home_name, 'item': f'{domain}/{lang}/'},
            {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': url}]})
    if key == 'services':
        nodes.append({'@type': 'OfferCatalog', '@id': url + '#services', 'name': h1,
                      'itemListElement': [{'@type': 'Offer', 'itemOffered': {
                          '@type': 'Service', 'name': cr.lv(s, 'title', lang), 'description': cr.lv(s, 'text', lang),
                          'provider': {'@id': f'{domain}/#business'}, 'areaServed': 'TR'}}
                          for s in cr.C['hizmetler']['items']]})
        page['mainEntity'] = {'@id': url + '#services'}
    if landing:
        if guide:
            main = url + '#article'
            nodes.append({'@type': 'Article', '@id': main, 'headline': h1, 'description': landing['answer'], 'url': url, 'inLanguage': lang,
                          'image': f'{domain}{OG_IMAGE}', 'datePublished': GUIDES_PUBLISHED, 'dateModified': modified,
                          'author': {'@id': f'{domain}/#business'}, 'publisher': {'@id': f'{domain}/#business'}, 'mainEntityOfPage': {'@id': page_id}})
        else:
            main = url + '#service'
            nodes.append({'@type': 'Service', '@id': main, 'name': h1, 'description': landing['answer'], 'url': url,
                          'provider': {'@id': f'{domain}/#business'}, 'areaServed': {'@type': 'Country', 'name': 'Türkiye'}})
        nodes.append({'@type': 'FAQPage', '@id': url + '#faq', 'inLanguage': lang, 'isPartOf': {'@id': page_id},
                      'mainEntity': [{'@type': 'Question', 'name': q[0], 'acceptedAnswer': {'@type': 'Answer', 'text': q[1]}}
                                     for q in landing['faq']]})
        page['mainEntity'] = {'@id': main}
    nodes.append(page)
    data = json.dumps({'@context': 'https://schema.org', '@graph': nodes}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace('</', '<\\/') + '\n</script>'


def write_files(dist, domain, site, pages, page_url, landing):
    open(os.path.join(dist, INDEXNOW_KEY + '.txt'), 'w', encoding='utf-8', newline='\n').write(INDEXNOW_KEY)
    # robots.txt — everything public is crawlable (search engines and AI assistants); panel/api are not.
    open(os.path.join(dist, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(
        'User-agent: *\nAllow: /\nDisallow: /panel/\nDisallow: /api/\n\n'
        f'Sitemap: {domain}/sitemap.xml\n')

    # sitemap.xml with hreflang pairs
    prio = {'index': '1.0', 'services': '0.9', 'pricing': '0.9', 'trendyol': '0.9', 'cis': '0.9', 'packing': '0.8', 'contact': '0.8', 'legal': '0.2'}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in site:
        for key in pages:
            alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{page_url(l, key)}"/>' for l in site)
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{domain}/"/>'
            out.append(f'  <url>\n    <loc>{page_url(lang, key)}</loc>\n    <lastmod>{dates.get(lang, key)}</lastmod>\n'
                       f'    <priority>{prio.get(key, "0.7")}</priority>{alts}\n  </url>')
    out.append('</urlset>')
    open(os.path.join(dist, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')

    # llms.txt — plain summary for AI assistants
    c = cr.C['iletisim']
    lines = ['# ELBRUS Fulfillment & Logistics', '',
             '> ' + cr.lv(cr.C['anasayfa'], 'lead', 'tr'), '> ' + cr.lv(cr.C['anasayfa'], 'lead', 'ru'), '',
             'ELBRUS Organizasyon ve Ticaret Ltd. Şti. — Silifke, Mersin, Türkiye. Hizmet dilleri: Türkçe, Rusça.', '',
             '## Rakamlar / Факты']
    for f in cr.C['rakamlar']['items']:
        lines.append(f"- {cr.lv(f, 'title', 'tr')} — {cr.lv(f, 'text', 'tr')} / {cr.lv(f, 'title', 'ru')} — {cr.lv(f, 'text', 'ru')}")
    lines += ['', '## Hizmetler / Услуги']
    for s in cr.C['hizmetler']['items']:
        lines.append(f"- {cr.lv(s, 'title', 'tr')} / {cr.lv(s, 'title', 'ru')}: {cr.lv(s, 'text', 'tr')}")
    for lang, label in (('tr', 'Sayfalar (Türkçe)'), ('ru', 'Страницы (русский)')):
        lines += ['', f'## {label}']
        for key in pages:
            p = site[lang]['pages'][key]
            name = p.get('h1') or p['title'].split(' — ')[0]
            lines.append(f"- [{name}]({page_url(lang, key)}): {p.get('desc') or p.get('lead', '')}")
    lines += ['', '## İletişim / Контакты',
              f"- Telefon / WhatsApp / Telegram: {c['phone']}",
              f"- Telegram: {c['telegram']}", f"- Instagram: {c['instagram']}",
              f"- Adres: {c['address_tr']}",
              f"- Çalışma saatleri: {c['hours_weekday_tr']}, {c['hours_saturday_tr']}", '']
    open(os.path.join(dist, 'llms.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))

    # llms-full.txt — the page texts themselves (topic pages, FAQ, price list) in plain form
    full = lines[:]
    for lang, faq_title, price_title in (('tr', 'Sıkça Sorulan Sorular', 'Fiyat listesi (KDV hariç)'), ('ru', 'Частые вопросы', 'Прайс-лист (без НДС)')):
        for key, texts in landing.items():
            d = texts[lang]
            full += [f"## {site[lang]['pages'][key]['h1']}", page_url(lang, key), '', f"**{d['question']}** {d['answer']}", *d['more'], '', f"### {d['cards_title']}"]
            full += [f'- {title}: {text}' for _, title, text in d['cards']]
            if d.get('table'):
                full += ['', f"### {d['table']['title']}", '| ' + ' | '.join(d['table']['head']) + ' |', '|---|---|---|']
                full += ['| ' + ' | '.join(r) + ' |' for r in d['table']['rows']]
            full += ['', *[f'**{q[0]}** {q[1]}' for q in d['faq']], '']
        full += [f'## {faq_title}', page_url(lang, 'faq'), '', *[f"**{cr.lv(q, 'q', lang)}** {cr.lv(q, 'a', lang)}" for q in cr.C['sss']['items']], '']
        full += [f'## {price_title}', page_url(lang, 'pricing'), '']
        for g in cr.C['fiyatlar']['groups']:
            full.append(f"### {cr.lv(g, 'title', lang)}")
            for r in g['rows']:
                unit = cr.lv(r, 'unit', lang)
                full.append(f"- {cr.lv(r, 'name', lang)}: {cr.lv(r, 'price', lang)}{' / ' + unit if unit else ''}. {cr.lv(r, 'desc', lang)}")
        full += ['', *[f'- {n}' for n in cr.C['fiyatlar'][f'notes_{lang}']], '']
    open(os.path.join(dist, 'llms-full.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(full))

    # 404 page (bilingual, not indexed)
    open(os.path.join(dist, '404.html'), 'w', encoding='utf-8', newline='\n').write(f'''<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <title>Sayfa bulunamadı / Страница не найдена — ELBRUS</title>
  <link rel="icon" href="/assets/img/favicon.png" type="image/png">
  <style>
    body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; text-align: center; background: #060908; color: #e8efe9; font-family: system-ui, sans-serif; padding: 24px; }}
    img {{ width: 220px; height: auto; }}
    a {{ color: #3ddc4a; font-weight: 700; margin: 0 10px; }}
  </style>
</head>
<body>
  <main>
    <img src="/assets/img/logo.png" alt="ELBRUS Fulfillment &amp; Logistics" width="720" height="264">
    <h1>404</h1>
    <p>Aradığınız sayfa bulunamadı. <span lang="ru">Страница не найдена.</span></p>
    <p><a href="/tr/">Ana sayfa</a> · <a href="/ru/" lang="ru">Главная</a></p>
  </main>
</body>
</html>
''')
