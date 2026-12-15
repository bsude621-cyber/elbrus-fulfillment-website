"""Target pages (Trendyol, packing, Russia/CIS sellers): body sections built from _src/landing.json.

The worked price example is calculated from content/fiyatlar.json, so price edits made in the panel keep it right.
"""
import json, os, re
import content_render as cr

e = cr.e
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'landing.json'), encoding='utf-8'))
ARROW = '<svg class="icon"><use href="#i-arrow"/></svg>'
TEXT = {
    'tr': dict(price_kicker='Örnek hesap', price_title='100 siparişin fulfillment maliyeti ne kadar?',
               price_sub='Varsayım: ayda 100 sipariş, her siparişte 1 ürün, ürün başına 1 desi, 100 ürün bir ay depoda.',
               head=['Kalem', 'Hesap', 'Tutar'], rows=['Ürün kabul', 'Depolama (1 ay)', 'Sipariş işleme (XS / S)'],
               total='Toplam', per='Sipariş başına', note='KDV ve kargo ücreti dahil değildir. Güncel fiyat listesinden hesaplanmıştır.',
               prices='Tüm fiyat listesi', faq_kicker='SSS', faq_title='Sıkça sorulan sorular',
               faq_sub='Başka bir sorunuz varsa Türkçe veya Rusça yazın.', all_faq='Tüm sorular',
               rel_kicker='İhtiyacınıza göre', rel_title='Size uygun hizmeti seçin', rel_more='İncele'),
    'ru': dict(price_kicker='Пример расчёта', price_title='Сколько стоит фулфилмент 100 заказов?',
               price_sub='Условия: 100 заказов в месяц, по 1 товару в заказе, 1 desi на товар, 100 товаров хранятся один месяц.',
               head=['Услуга', 'Расчёт', 'Сумма'], rows=['Приёмка товара', 'Хранение (1 месяц)', 'Обработка заказов (XS / S)'],
               total='Итого', per='На один заказ', note='Без НДС и стоимости доставки (карго). Рассчитано по действующему прайс-листу.',
               prices='Весь прайс-лист', faq_kicker='FAQ', faq_title='Частые вопросы',
               faq_sub='Остались вопросы? Напишите нам на русском или турецком.', all_faq='Все вопросы',
               rel_kicker='Под вашу задачу', rel_title='Выберите подходящую услугу', rel_more='Подробнее'),
}


def _price(name_tr):
    """Numeric price of a price-list row; None if the row was renamed or is not a plain amount."""
    for g in cr.C['fiyatlar'].get('groups', []):
        for r in g.get('rows', []):
            if r.get('name_tr') == name_tr:
                m = re.fullmatch(r'\s*(\d+(?:[.,]\d+)?)\s*₺\s*', str(r.get('price_tr', '')))
                return float(m.group(1).replace(',', '.')) if m else None
    return None


def _money(v, lang):
    whole, frac = f'{v:,.2f}'.split('.')
    whole = whole.replace(',', '.' if lang == 'tr' else ' ')
    return whole + ('' if frac == '00' else ',' + frac) + ' ₺'


def price_example(lang, pricing_href):
    prices = [_price('Ürün kabul'), _price('Depolama'), _price('XS / S — 5 desiye kadar')]
    if None in prices:
        return ''
    t, n = TEXT[lang], 100
    total = sum(p * n for p in prices)
    row = lambda name, calc, amount: (f'<tr><th scope="row">{e(name)}</th><td class="pl-desc">{e(calc)}</td>'
                                      f'<td class="pl-price">{amount}</td></tr>')
    rows = [row(name, f'{n} × {_money(p, lang)}', _money(p * n, lang)) for name, p in zip(t['rows'], prices)]
    rows.append(row(t['total'], f"{t['per']}: {_money(total / n, lang)}", _money(total, lang)))
    th = ''.join(f'<th scope="col">{e(h)}</th>' for h in t['head'])
    return f'''<section class="section">
  <div class="container">
    <div class="section-head">
      <div class="reveal"><span class="kicker">{e(t['price_kicker'])}</span><h2>{e(t['price_title'])}</h2></div>
      <p class="section-sub reveal reveal-d1">{e(t['price_sub'])}</p>
    </div>
    <div class="pl-group reveal"><table class="pl-table"><thead><tr>{th}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
    <div class="pl-foot reveal"><p class="pl-notes pl-plain">{e(t['note'])}</p><a class="link-arrow" href="{pricing_href}">{e(t['prices'])} {ARROW}</a></div>
  </div>
</section>'''


def related(lang, items):
    """Cards linking to the target pages. items = [(icon, title, text, href)]"""
    t = TEXT[lang]
    cards = '\n'.join(
        f'      <article class="card reveal{cr.DELAY[i % 3]}"><div class="card-ic"><svg class="icon"><use href="#{ic}"/></svg></div>'
        f'<h3>{e(title)}</h3><p>{e(text)}</p><a class="link-arrow card-link" href="{href}">{e(t["rel_more"])}<span class="sr-only">: {e(title)}</span> {ARROW}</a></article>'
        for i, (ic, title, text, href) in enumerate(items))
    return f'''<section class="section section-alt">
  <div class="container">
    <div class="section-head center reveal"><span class="kicker">{e(t['rel_kicker'])}</span><h2>{e(t['rel_title'])}</h2></div>
    <div class="cards cards-{len(items)}">
{cards}
    </div>
  </div>
</section>'''


def page(lang, key, pricing_href, faq_href):
    d, t = DATA[key][lang], TEXT[lang]
    more = ''.join(f'<p>{e(p)}</p>' for p in d['more'])
    cards = '\n'.join(
        f'      <article class="card reveal{cr.DELAY[i % 3]}"><span class="card-num">{i + 1:02d}</span><div class="card-ic"><svg class="icon"><use href="#{ic}"/></svg></div>'
        f'<h3>{e(title)}</h3><p>{e(text)}</p></article>' for i, (ic, title, text) in enumerate(d['cards']))
    faq = []
    for i, q in enumerate(d['faq']):
        src = f'<p><a class="answer-src" href="{e(q[2])}" target="_blank" rel="noopener">{e(q[3])}</a></p>' if len(q) > 2 else ''
        faq.append(f'        <details{" open" if i == 0 else ""}><summary>{e(q[0])}<span class="pm"><svg class="icon"><use href="#i-plus"/></svg></span></summary>'
                   f'<div class="answer"><p>{e(q[1])}</p>{src}</div></details>')
    out = [f'''<section class="section">
  <div class="container about-grid">
    <div class="reveal"><span class="kicker">{e(d['kicker'])}</span><h2>{e(d['question'])}</h2></div>
    <div class="about-text reveal reveal-d1"><p class="answer-lead"><strong>{e(d['answer'])}</strong></p>{more}</div>
  </div>
</section>''', f'''<section class="section section-alt">
  <div class="container">
    <div class="section-head center reveal"><span class="kicker">{e(d['cards_kicker'])}</span><h2>{e(d['cards_title'])}</h2></div>
    <div class="cards">
{cards}
    </div>
  </div>
</section>''']
    if d.get('price'):
        out.append(price_example(lang, pricing_href))
    out.append(f'''<section class="section">
  <div class="container">
    <div class="faq-grid">
      <div class="faq-aside reveal"><span class="kicker">{e(t['faq_kicker'])}</span><h2>{e(t['faq_title'])}</h2><p class="section-sub">{e(t['faq_sub'])}</p>
        <a class="link-arrow" href="{faq_href}">{e(t['all_faq'])} {ARROW}</a></div>
      <div class="faq-list reveal reveal-d1">
{chr(10).join(faq)}
      </div>
    </div>
  </div>
</section>''')
    return '\n\n'.join(x for x in out if x)
