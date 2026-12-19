"""Tell Bing and Yandex (IndexNow) which pages exist. Run by hand AFTER a deploy is live:  python _src/indexnow.py"""
import json, re, urllib.request
from seo import INDEXNOW_KEY

HOST = 'elbrus-fl.com'


def get(url):
    return urllib.request.urlopen(url, timeout=20).read().decode()


def main():
    if get(f'https://{HOST}/{INDEXNOW_KEY}.txt').strip() != INDEXNOW_KEY:
        raise SystemExit('key file is not live yet')
    urls = re.findall(r'<loc>(.*?)</loc>', get(f'https://{HOST}/sitemap.xml'))
    body = json.dumps({'host': HOST, 'key': INDEXNOW_KEY, 'urlList': urls}).encode()
    for api in ('https://api.indexnow.org/indexnow', 'https://yandex.com/indexnow'):
        req = urllib.request.Request(api, data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
        try:
            print(api, urllib.request.urlopen(req, timeout=20).status, len(urls), 'urls')
        except Exception as err:
            print(api, 'failed:', err)


if __name__ == '__main__':
    main()
