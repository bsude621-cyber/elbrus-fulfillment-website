"""Renders the editable content (content/*.json, managed from /admin) into the page templates."""
import html, json, os, re
from urllib.parse import quote

C = {}  # content/<name>.json  ->  C['<name>']

PL_TEXT = {
    'tr': dict(kicker='Fiyat listesi {year}', title='Hizmet fiyat listesi', sub='Tüm fiyatlar Türk lirası (₺) cinsindendir ve KDV hariçtir.',
               head=['Hizmet', 'Açıklama', 'Fiyat', 'Birim'], cta='Size özel teklif alın'),
    'ru': dict(kicker='Прайс-лист {year}', title='Цены на услуги фулфилмента', sub='Все цены указаны в турецких лирах (₺) без НДС.',
               head=['Услуга', 'Описание', 'Стоимость', 'Единица'], cta='Получить индивидуальный расчёт'),
}
CONTACT_LABELS = {
    'tr': dict(addr='Depo adresi', hours='Çalışma saatleri', phone='Telefon', tg="Telegram'dan yazın", mail='E-posta'),
    'ru': dict(addr='Адрес склада', hours='Часы работы', phone='Телефон', tg='Написать в Telegram', mail='E-mail'),
}
DELAY = ['', ' reveal-d1', ' reveal-d2', ' reveal-d3']


def load(content_dir):
    C.clear()
    for f in sorted(os.listdir(content_dir)):
        if f.endswith('.json'):
            C[f[:-5]] = json.load(open(os.path.join(content_dir, f), encoding='utf-8'))


def e(v):
    return html.escape(str(v if v is not None else ''), quote=False).replace('"', '&quot;')


def lv(obj, key, lang):
    """Value of a field for one language: key_tr / key_ru first, then plain key."""
    if f'{key}_{lang}' in obj:
        return obj[f'{key}_{lang}']
    return obj.get(key, '')


def whatsapp_url():
    return 'https://wa.me/' + re.sub(r'\D', '', str(C['iletisim'].get('whatsapp', '')))


def blocks(lang):
    T = lambda o, k: e(lv(o, k, lang))
    out = {}
    out['facts'] = '\n'.join(
        f'    <div class="fact reveal{DELAY[i % 4]}"><span class="fact-ic"><svg class="icon"><use href="#{e(it.get("icon"))}"/></svg></span>'
        f'<div><strong>{T(it, "title")}</strong><span>{T(it, "text")}</span></div></div>'
        for i, it in enumerate(C['rakamlar'].get('items', [])))
    out['services'] = '\n'.join(
        f'      <article class="card reveal{DELAY[i % 3]}"><span class="card-num">{i + 1:02d}</span><div class="card-ic"><svg class="icon"><use href="#{e(it.get("icon"))}"/></svg></div>'
        f'<h3>{T(it, "title")}</h3><p>{T(it, "text")}</p></article>'
        for i, it in enumerate(C['hizmetler'].get('items', [])))
    out['audience'] = '\n'.join(
        f'      <div class="aud reveal{DELAY[i % 3]}"><img class="aud-photo" src="{e(it.get("photo"))}" alt="" loading="lazy" width="800" height="537">'
        f'<div class="aud-body"><span class="aud-ic"><svg class="icon"><use href="#{e(it.get("icon"))}"/></svg></span><div><h3>{T(it, "title")}</h3><p>{T(it, "text")}</p></div></div></div>'
        for i, it in enumerate(C['kimler-icin'].get('items', [])))
    faq = []
    for i, it in enumerate(C['sss'].get('items', [])):
        faq.append('        <details' + (' open' if i == 0 else '') + '>\n'
                   f'          <summary>{T(it, "q")}<span class="pm"><svg class="icon"><use href="#i-plus"/></svg></span></summary>\n'
                   f'          <div class="answer"><p>{T(it, "a")}</p></div>\n'
                   '        </details>')
    out['faq'] = '\n'.join(faq)
    out['hero_points'] = '\n'.join(f'        <li><svg class="icon"><use href="#i-check"/></svg>{e(p)}</li>' for p in lv(C['anasayfa'], 'points', lang) or [])
    out['about_paragraphs'] = '\n'.join(f'      <p>{e(p)}</p>' for p in lv(C['hakkimizda'], 'paragraphs', lang) or [])

    c, L = C['iletisim'], CONTACT_LABELS[lang]
    icon = lambda n: f'<span class="c-ic"><svg class="icon"><use href="#i-{n}"/></svg></span>'
    rows = [f'<li><div>{icon("pin")}<span><small>{L["addr"]}</small><strong>{T(c, "address")}</strong></span></div></li>',
            f'<li><div>{icon("clock")}<span><small>{L["hours"]}</small><strong>{T(c, "hours_weekday")}<br>{T(c, "hours_saturday")}</strong></span></div></li>']
    if c.get('phone'):
        tel = re.sub(r'[^0-9+]', '', c['phone'])
        rows.append(f'<li><a href="tel:{e(tel)}">{icon("phone")}<span><small>{L["phone"]}</small><strong>{e(c["phone"])}</strong></span></a></li>')
    if c.get('whatsapp'):
        rows.append(f'<li><a href="{whatsapp_url()}" target="_blank" rel="noopener">{icon("whatsapp")}<span><small>WhatsApp</small><strong>{e(c.get("phone") or c["whatsapp"])}</strong></span></a></li>')
    if c.get('telegram'):
        rows.append(f'<li><a href="{e(c["telegram"])}" target="_blank" rel="noopener">{icon("telegram")}<span><small>Telegram</small><strong>{L["tg"]}</strong></span></a></li>')
    if c.get('email'):
        rows.append(f'<li><a href="mailto:{e(c["email"])}">{icon("mail")}<span><small>{L["mail"]}</small><strong>{e(c["email"])}</strong></span></a></li>')
    if c.get('instagram'):
        rows.append(f'<li><a href="{e(c["instagram"])}" target="_blank" rel="noopener">{icon("instagram")}<span><small>Instagram</small><strong>{e(c.get("instagram_handle") or "Instagram")}</strong></span></a></li>')
    out['contact_list'] = '\n'.join('        ' + r for r in rows)
    return out


def render(text, lang, mode='html'):
    """Fill {{> block }} lists and {{ file.field }} values. mode='json' escapes for JSON-LD."""
    b = blocks(lang)
    text = re.sub(r'\{\{> *([a-z_]+) *\}\}', lambda m: b[m.group(1)], text)
    hero = C['anasayfa'].get('hero_image') or '/assets/img/hero.webp'
    special = {
        'whatsapp_url': whatsapp_url(),
        'map_query_url': quote(str(C['iletisim'].get('map_query', ''))),
        'hero_srcset': ' srcset="/assets/img/hero-sm.webp 960w, /assets/img/hero.webp 1920w" sizes="100vw"' if hero == '/assets/img/hero.webp' else '',
    }

    def tok(m):
        k = m.group(1)
        if k in special:
            return special[k]
        f, _, key = k.partition('.')
        v = lv(C[f], key, lang)
        return json.dumps(str(v), ensure_ascii=False)[1:-1] if mode == 'json' else e(v)

    return re.sub(r'\{\{ *([a-z0-9_.\-]+) *\}\}', tok, text)


def pricelist(lang, contact_href):
    d, t = C['fiyatlar'], PL_TEXT[lang]
    h = t['head']
    out = ['<section class="section" id="fiyat-listesi">',
           '  <div class="container">',
           '    <div class="section-head">',
           '      <div class="reveal">',
           f'        <span class="kicker">{e(t["kicker"].format(year=d.get("year", "")))}</span>',
           f'        <h2>{t["title"]}</h2>',
           '      </div>',
           f'      <p class="section-sub reveal reveal-d1">{t["sub"]}</p>',
           '    </div>',
           '    <div class="pricelist">']
    for g in d.get('groups', []):
        note = lv(g, 'note', lang)
        note = f'<span class="pl-note">{e(note)}</span>' if note else ''
        out += ['      <div class="pl-group reveal">',
                f'        <div class="pl-head"><span class="pl-ic"><svg class="icon"><use href="#{e(g.get("icon"))}"/></svg></span><h3>{e(lv(g, "title", lang))}</h3>{note}</div>',
                '        <table class="pl-table">',
                f'          <thead><tr><th scope="col">{h[0]}</th><th scope="col">{h[1]}</th><th scope="col">{h[2]}</th><th scope="col">{h[3]}</th></tr></thead>',
                '          <tbody>']
        for r in g.get('rows', []):
            price = e(lv(r, 'price', lang))
            if r.get('free'):
                price = f'<span class="badge">{price}</span>'
            out.append(f'            <tr><th scope="row">{e(lv(r, "name", lang))}</th><td class="pl-desc">{e(lv(r, "desc", lang))}</td>'
                       f'<td class="pl-price">{price}</td><td class="pl-unit">{e(lv(r, "unit", lang))}</td></tr>')
        out += ['          </tbody>', '        </table>', '      </div>']
    out += ['    </div>', '    <div class="pl-foot reveal">', '      <ul class="pl-notes">']
    out += [f'        <li>{e(n)}</li>' for n in lv(d, 'notes', lang) or []]
    out += ['      </ul>',
            f'      <a class="btn btn-primary" href="{contact_href}">{t["cta"]} <svg class="icon"><use href="#i-arrow"/></svg></a>',
            '    </div>', '  </div>', '</section>']
    return '\n'.join(out)
