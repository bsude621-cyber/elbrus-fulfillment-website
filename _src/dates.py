"""Real "last changed" date per page, for sitemap.xml and dateModified.

_src/lastmod.json keeps a fingerprint of each page's text and the date it last changed. If the text still
matches, that date is used; if it was edited since (for example from the panel), the build date is used.
Run `python _src/build.py --stamp` before committing text changes to record the new dates.
"""
import datetime, hashlib, json, os, re

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lastmod.json')
SAVED = json.load(open(PATH, encoding='utf-8')) if os.path.exists(PATH) else {}
NOW = {}


def add(lang, key, body):
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body)).strip()
    digest = hashlib.sha256(text.encode()).hexdigest()[:16]
    old = SAVED.get(f'{lang}/{key}')
    NOW[f'{lang}/{key}'] = old if old and old[0] == digest else [digest, datetime.date.today().isoformat()]


def get(lang, key):
    return NOW[f'{lang}/{key}'][1]


def save():
    with open(PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(NOW, f, indent=1)
        f.write('\n')
