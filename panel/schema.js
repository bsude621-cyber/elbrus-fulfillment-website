// What the panel lets you edit. Each section = one content/<file>.json.
// Field types: string, text, image, select, boolean, strings (list of texts), list (list of objects).
// bi(name, label, type) makes a TR + RU pair shown side by side (stored as name_tr / name_ru).

const ICONS = [
  ['i-warehouse', 'Depo'], ['i-receive', 'Kutu / kabul'], ['i-pack', 'Paket'], ['i-orders', 'Sipariş listesi'],
  ['i-truck', 'Kamyon'], ['i-chart', 'Grafik'], ['i-panel', 'Panel'], ['i-return', 'İade'], ['i-link', 'Entegrasyon'],
  ['i-container', 'Konteyner'], ['i-tag', 'Etiket'], ['i-clock', 'Saat'], ['i-store', 'Mağaza'], ['i-bag', 'Alışveriş çantası'],
  ['i-laptop', 'Bilgisayar'], ['i-factory', 'Fabrika'], ['i-globe', 'Dünya'], ['i-shield', 'Kalkan'], ['i-zap', 'Şimşek'],
  ['i-sliders', 'Ayar'], ['i-headset', 'Destek'], ['i-chat', 'Sohbet'], ['i-shelves', 'Raf'], ['i-cart', 'Sepet'],
  ['i-checkc', 'Onay'], ['i-pin', 'Konum'], ['i-anchor', 'Liman / çapa'],
];
const icon = { name: 'icon', label: 'İkon', type: 'select', options: ICONS };
const bi = (name, label, type = 'string', extra = {}) => ({ pair: true, name, label, type, ...extra });

export const SECTIONS = [
  {
    file: 'iletisim', title: 'İletişim bilgileri',
    help: 'Telefon, WhatsApp, Telegram, Instagram, e-posta, adres, çalışma saatleri ve harita. Sitenin tüm sayfalarında kullanılır.',
    fields: [
      { name: 'phone', label: 'Telefon (sitede görünen hali)', hint: 'Örn. +90 534 882 65 27' },
      { name: 'whatsapp', label: 'WhatsApp numarası', hint: 'Sadece rakam, ülke koduyla. Örn. 905348826527', pattern: '^[0-9]{10,15}$', patternMsg: 'Sadece rakam yazın (10–15 hane), ülke kodu dahil.' },
      { name: 'telegram', label: 'Telegram linki', hint: 'Örn. https://t.me/...' },
      { name: 'instagram', label: 'Instagram linki' },
      { name: 'instagram_handle', label: 'Instagram kullanıcı adı (görünen)', hint: 'Örn. @fulfillment_logistics_01' },
      { name: 'email', label: 'E-posta', hint: 'Teklif formu da bu adrese gider.' },
      bi('address', 'Depo adresi', 'text'),
      bi('address_short', 'Kısa adres (alt bilgide)'),
      bi('hours_weekday', 'Çalışma saatleri — hafta içi'),
      bi('hours_saturday', 'Çalışma saatleri — cumartesi'),
      { name: 'map_query', label: 'Haritada gösterilecek yer', hint: "Google Haritalar'da aratılan yer adı veya adres." },
      { name: 'map_link', label: 'Google Haritalar linki', hint: "'Haritada aç' bağlantısı (maps.app.goo.gl/...)" },
    ],
  },
  {
    file: 'fiyatlar', title: 'Fiyat listesi',
    help: 'Tarifeler sayfasındaki fiyat tablosu. Fiyatları ₺ işaretiyle yazın, örn. 5,75 ₺',
    fields: [
      { name: 'year', label: 'Fiyat listesi yılı' },
      {
        name: 'groups', label: 'Fiyat grupları', type: 'list', summary: 'title_tr', addLabel: 'Grup ekle',
        fields: [
          icon,
          bi('title', 'Grup adı'),
          bi('note', 'Grup notu', 'string', { optional: true }),
          {
            name: 'rows', label: 'Satırlar', type: 'list', summary: r => `${r.name_tr || ''} — ${r.price_tr || ''}`, addLabel: 'Satır ekle',
            fields: [
              bi('name', 'Hizmet'),
              bi('desc', 'Açıklama', 'text', { optional: true }),
              bi('price', 'Fiyat', 'string', { hint: 'Örn. 34,60 ₺ / Talep üzerine' }),
              bi('unit', 'Birim', 'string', { optional: true, hint: 'Örn. sipariş, adet, desi / ay' }),
              { name: 'free', label: "Yeşil 'ücretsiz' etiketiyle göster", type: 'boolean' },
            ],
          },
        ],
      },
      { name: 'notes_tr', label: 'Tablo altı notlar — TR', type: 'strings' },
      { name: 'notes_ru', label: 'Tablo altı notlar — RU', type: 'strings' },
    ],
  },
  {
    file: 'sss', title: 'Sıkça sorulan sorular',
    fields: [{
      name: 'items', label: 'Sorular', type: 'list', summary: 'q_tr', addLabel: 'Soru ekle',
      fields: [bi('q', 'Soru'), bi('a', 'Cevap', 'text')],
    }],
  },
  {
    file: 'anasayfa', title: 'Ana sayfa giriş bölümü',
    fields: [
      { name: 'hero_image', label: 'Giriş görseli', type: 'image', hint: 'Geniş, yatay bir görsel (en az 1920 px genişlik).' },
      bi('eyebrow', 'Üst küçük etiket'),
      bi('title1', 'Başlık 1. satır (beyaz)'),
      bi('title2', 'Başlık 2. satır (yeşil)'),
      bi('lead', 'Açıklama', 'text'),
      { name: 'points_tr', label: 'Onay işaretli maddeler — TR', type: 'strings' },
      { name: 'points_ru', label: 'Onay işaretli maddeler — RU', type: 'strings' },
    ],
  },
  {
    file: 'rakamlar', title: 'Bilgi şeridi (rakamlar)',
    help: "Ana sayfada ve Hakkımızda'da görünen kutular (aynı gün kargo, 500+ sipariş, 120 m² …).",
    fields: [{ name: 'items', label: 'Kutular', type: 'list', summary: 'title_tr', addLabel: 'Kutu ekle', fields: [icon, bi('title', 'Başlık'), bi('text', 'Alt yazı')] }],
  },
  {
    file: 'hizmetler', title: 'Hizmet kartları',
    fields: [{ name: 'items', label: 'Kartlar', type: 'list', summary: 'title_tr', addLabel: 'Kart ekle', fields: [icon, bi('title', 'Başlık'), bi('text', 'Metin', 'text')] }],
  },
  {
    file: 'kimler-icin', title: 'Kimler için kartları',
    fields: [{
      name: 'items', label: 'Kartlar', type: 'list', summary: 'title_tr', addLabel: 'Kart ekle',
      fields: [{ name: 'photo', label: 'Görsel', type: 'image' }, icon, bi('title', 'Başlık'), bi('text', 'Metin', 'text')],
    }],
  },
  {
    file: 'hakkimizda', title: 'Hakkımızda metni',
    fields: [
      bi('heading', 'Başlık'),
      { name: 'paragraphs_tr', label: 'Paragraflar — TR', type: 'strings', multiline: true },
      { name: 'paragraphs_ru', label: 'Paragraflar — RU', type: 'strings', multiline: true },
    ],
  },
];

// Russian shown next to the Turkish section titles and field labels in the panel.
export const RU = {
  'İletişim bilgileri': 'Контактная информация',
  'Fiyat listesi': 'Прайс-лист',
  'Sıkça sorulan sorular': 'Частые вопросы',
  'Ana sayfa giriş bölümü': 'Главный экран сайта',
  'Bilgi şeridi (rakamlar)': 'Информационная полоса (цифры)',
  'Hizmet kartları': 'Карточки услуг',
  'Kimler için kartları': 'Карточки «Для кого»',
  'Hakkımızda metni': 'Текст «О компании»',
  'İkon': 'Иконка',
  'Telefon (sitede görünen hali)': 'Телефон (как на сайте)',
  'WhatsApp numarası': 'Номер WhatsApp',
  'Telegram linki': 'Ссылка на Telegram',
  'Instagram linki': 'Ссылка на Instagram',
  'Instagram kullanıcı adı (görünen)': 'Имя в Instagram (на сайте)',
  'E-posta': 'E-mail',
  'Depo adresi': 'Адрес склада',
  'Kısa adres (alt bilgide)': 'Краткий адрес (внизу сайта)',
  'Çalışma saatleri — hafta içi': 'Часы работы — будни',
  'Çalışma saatleri — cumartesi': 'Часы работы — суббота',
  'Haritada gösterilecek yer': 'Место на карте',
  'Google Haritalar linki': 'Ссылка на Google Карты',
  'Fiyat listesi yılı': 'Год прайс-листа',
  'Fiyat grupları': 'Группы цен',
  'Grup adı': 'Название группы',
  'Grup notu': 'Примечание к группе',
  'Satırlar': 'Строки',
  'Hizmet': 'Услуга',
  'Açıklama': 'Описание',
  'Fiyat': 'Цена',
  'Birim': 'Единица',
  "Yeşil 'ücretsiz' etiketiyle göster": 'Показать с зелёной меткой «бесплатно»',
  'Tablo altı notlar — TR': 'Примечания под таблицей — TR',
  'Tablo altı notlar — RU': 'Примечания под таблицей — RU',
  'Sorular': 'Вопросы',
  'Soru': 'Вопрос',
  'Cevap': 'Ответ',
  'Giriş görseli': 'Главное изображение',
  'Üst küçük etiket': 'Маленькая надпись сверху',
  'Başlık 1. satır (beyaz)': 'Заголовок, 1-я строка (белая)',
  'Başlık 2. satır (yeşil)': 'Заголовок, 2-я строка (зелёная)',
  'Onay işaretli maddeler — TR': 'Пункты с галочкой — TR',
  'Onay işaretli maddeler — RU': 'Пункты с галочкой — RU',
  'Kutular': 'Блоки',
  'Başlık': 'Заголовок',
  'Alt yazı': 'Подпись',
  'Kartlar': 'Карточки',
  'Metin': 'Текст',
  'Görsel': 'Изображение',
  'Paragraflar — TR': 'Абзацы — TR',
  'Paragraflar — RU': 'Абзацы — RU',
};
