"""Shared initial-HTML metadata and evidence-date contract for the ten pages."""
import html
import json
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

SITE_NAME = '호반써밋 첨단3지구 · 모하모아'
ALLOWED_SEARCH_BOTS = ['Googlebot', 'Googlebot-Image', 'Yeti', 'Daumoa', 'Bingbot', 'Applebot']
ALLOWED_AI_BOTS = [
    'OAI-SearchBot',
    'ChatGPT-User',
    'PerplexityBot',
    'Perplexity-User',
    'Claude-SearchBot',
    'Claude-User',
    'Google-Extended',
]
BLOCKED_SCRAPER_BOTS = [
    'Bytespider',
    'CCBot',
    'GPTBot',
    'ClaudeBot',
    'meta-externalagent',
    'Amazonbot',
    'AhrefsBot',
    'SemrushBot',
    'MJ12bot',
    'DotBot',
    'BLEXBot',
    'DataForSeoBot',
]
RASTER_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp')
NOTO_SANS_KR_HREF = 'https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300..900&display=swap'
NOTO_SANS_KR_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    f'<link rel="stylesheet" href="{NOTO_SANS_KR_HREF}">'
)


def load_dates():
    values = json.loads((ROOT / 'concepts/page-dates.json').read_text(encoding='utf-8'))
    for value in [values['page_updated_at'], values['deployed_at'], *values['records'].values()]:
        if value is not None:
            date.fromisoformat(value)
    return values


def time_tag(value, kind):
    return '<time data-date-kind="' + kind + '" datetime="' + value + '">' + value.replace('-', '.') + '</time>'


def load_verification(ident):
    """Read optional site verification tokens without fabricating keys."""
    path = ROOT / 'concepts/site-verification.json'
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding='utf-8'))
    entry = raw.get(ident, {})
    return {
        k: v
        for k, v in entry.items()
        if k in ('naver-site-verification', 'google-site-verification', 'msvalidate.01') and v
    }


def robots_meta_tags(publish=False):
    """Return robots meta tags for local preview (noindex) or production release."""
    if not publish:
        return '<meta name="robots" content="noindex,follow">'
    directive = 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'
    return (
        f'<meta name="robots" content="{directive}">'
        f'<meta name="googlebot" content="{directive}">'
    )


def render_robots_txt(origin, publish=False):
    """Render robots.txt allowing search/AI citation bots and blocking unauthorized scrapers."""
    lines = []
    for bot in ALLOWED_SEARCH_BOTS + ALLOWED_AI_BOTS:
        lines.extend([f'User-agent: {bot}', 'Allow: /', ''])
    for bot in BLOCKED_SCRAPER_BOTS:
        lines.extend([f'User-agent: {bot}', 'Disallow: /', ''])
    lines.extend(['User-agent: *', 'Allow: /'])
    if publish:
        lines.append(f'Sitemap: {origin.rstrip("/")}/sitemap.xml')
    else:
        lines.append('# Local draft: noindex in HTML and HTTP headers; sitemap is a release candidate, not submitted.')
    return '\n'.join(lines) + '\n'


def render_404_html():
    """Return a clean 404 HTML page with a single title and single noindex, nofollow meta."""
    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex, nofollow">'
        '<title>페이지를 찾을 수 없습니다 | 호반써밋 첨단3지구</title>'
        f'{NOTO_SANS_KR_LINKS}'
        '<style>body{font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif}</style>'
        '</head><body><h1>페이지를 찾을 수 없습니다.</h1>'
        '<p>요청하신 주소가 없거나 이동되었습니다.</p>'
        '<a href="/">호반써밋 첨단3지구 홈으로</a></body></html>'
    )


def render_redirects(origin):
    """Return Cloudflare Pages _redirects rules enforcing HTTPS and non-www canonical host."""
    host = urlsplit(origin).netloc.removeprefix('www.')
    return (
        f'http://{host}/* https://{host}/:splat 301!\n'
        f'http://www.{host}/* https://{host}/:splat 301!\n'
        f'https://www.{host}/* https://{host}/:splat 301!\n'
    )


def route_og_image(ident, route_key=None, hero_asset=None):
    """Return a raster asset filename and alt text tailored to version and route."""
    odd = int(ident) % 2 == 1
    if not route_key:
        filename = hero_asset or ('rendered-exterior-01-1768.webp' if odd else 'rendered-exterior-02-1768.webp')
        return filename, '호반써밋 첨단3지구 단지 투시도'
    if route_key == 'overview':
        return ('official-exterior-01-1920.webp' if odd else 'official-exterior-02-1920.webp'), '호반써밋 첨단3지구 A7·A8블록 단지 외관 투시도'
    if route_key == 'location':
        return 'location.jpg', '호반써밋 첨단3지구 A7·A8블록 입지환경 지도'
    if route_key == 'premium':
        return ('official-community-a7.jpg' if ident in ('01', '05', '06', '07', '09') else 'official-community-a8.jpg'), '호반써밋 첨단3지구 커뮤니티 시설 구성도'
    if route_key == 'arrangement':
        return ('block-a7.jpg' if odd else 'block-a8.jpg'), '호반써밋 첨단3지구 단지배치도'
    if route_key == 'types':
        unit_map = {
            '01': 'unit-84a.jpg', '05': 'unit-84a.jpg', '06': 'unit-84a.jpg', '09': 'unit-84a.jpg',
            '02': 'unit-84b.jpg', '07': 'unit-84b.jpg',
            '03': 'unit-117a.jpg', '04': 'unit-117a.jpg', '10': 'unit-117a.jpg',
            '08': 'unit-117b.jpg',
        }
        return unit_map[ident], '호반써밋 첨단3지구 주택형 공식 평면도'
    if route_key == 'cost':
        return ('official-design-a7-1200.webp' if odd else 'official-design-a8-1200.webp'), '호반써밋 첨단3지구 단지 조감도와 분양가 안내'
    if route_key == 'calculator':
        return ('official-design-a8-1200.webp' if odd else 'official-design-a7-1200.webp'), '호반써밋 첨단3지구 분양계산기 안내'
    if route_key == 'directions':
        return ('official-exterior-02-1920.webp' if odd else 'official-exterior-01-1920.webp'), '호반써밋 첨단3지구 모델하우스 방문 안내'
    if route_key == 'pyeong':
        return ('unit-135.jpg' if odd else 'unit-117a.jpg'), '호반써밋 첨단3지구 주택형 평수 변환기'
    if route_key == 'score':
        return ('official-exterior-01.jpg' if odd else 'official-exterior-02.jpg'), '호반써밋 첨단3지구 청약 가점 계산기'
    if route_key == 'loan':
        return ('official-design-a7.jpg' if odd else 'official-design-a8.jpg'), '호반써밋 첨단3지구 대출 상환 계산기'
    return (hero_asset or 'rendered-exterior-01-1768.webp'), '호반써밋 첨단3지구 단지 투시도'


def apply_contract(page, editorial, dates=None):
    dates = dates or load_dates()
    # Only labelled review dates change. Publication dates, prices and schedules are untouched.
    for original, value in dates['records'].items():
        page = re.sub(r'(확인일\s*)' + re.escape(original),
                      lambda m: m[1] + time_tag(value, 'record'), page)
    topic = editorial.get('h1_topic')
    if topic:
        page = re.sub(r'(<h1>)(.*?)(</h1>)',
                      lambda m: m[1] + m[2] + '<span class="h1-topic">' + html.escape(topic) + '</span>' + m[3],
                      page, count=1, flags=re.S)
    canonical = editorial['url']
    hero = re.search(r'<img class="hero-image" src="[^"]*/assets/([^"/]+)"', page)
    image = canonical + 'assets/' + hero[1] if hero else canonical + 'assets/rendered-exterior-01-1768.webp'
    title_esc = html.escape(editorial['title'], quote=True)
    desc_esc = html.escape(editorial['description'], quote=True)
    alt_esc = html.escape('호반써밋 첨단3지구 단지 투시도', quote=True)
    site_esc = html.escape(SITE_NAME, quote=True)
    metadata = (
        '<link rel="canonical" href="' + html.escape(canonical, quote=True) + '">'
        '<meta property="og:url" content="' + html.escape(canonical, quote=True) + '">'
        '<meta property="og:site_name" content="' + site_esc + '">'
        '<meta property="og:image" content="' + image + '">'
        '<meta property="og:image:alt" content="' + alt_esc + '">'
        '<meta name="twitter:card" content="summary_large_image">'
        '<meta name="twitter:title" content="' + title_esc + '">'
        '<meta name="twitter:description" content="' + desc_esc + '">'
        '<meta name="twitter:image" content="' + image + '">'
        '<meta name="twitter:image:alt" content="' + alt_esc + '">'
    )
    page = page.replace('</head>', metadata + '</head>', 1)
    dates_html = '<p class="page-dates">페이지 업데이트: ' + time_tag(dates['page_updated_at'], 'updated')
    if dates['deployed_at']:
        dates_html += ' · 운영 배포일: ' + time_tag(dates['deployed_at'], 'deployed')
    dates_html += '</p>'
    return page.replace('</footer>', dates_html + '</footer>', 1)


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.in_title = False
        self.title_text = ''
        self.items = {}
        self.link_rels = {}
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'head':
            self.in_head = True
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.in_title = True
        key = None
        if tag == 'title':
            key = 'title'
        elif tag == 'meta':
            key = attrs.get('name', attrs.get('property'))
        elif tag == 'link':
            rel = attrs.get('rel', '')
            if rel in ('shortcut icon', 'icon', 'apple-touch-icon'):
                self.link_rels.setdefault(rel, []).append((self.in_head, attrs))
            if rel == 'canonical':
                key = 'canonical'
        if key:
            self.items.setdefault(key, []).append((self.in_head, attrs))

    def handle_data(self, data):
        if self.in_title:
            self.title_text += data

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False
        if tag == 'title':
            self.in_title = False


def verify_contract(page, editorial):
    p = Metadata()
    p.feed(page)
    required = [
        'title', 'description', 'robots', 'canonical',
        'og:title', 'og:description', 'og:url', 'og:image', 'og:image:alt', 'og:site_name',
        'twitter:card', 'twitter:title', 'twitter:description', 'twitter:image', 'twitter:image:alt',
    ]
    for key in required:
        assert len(p.items.get(key, [])) == 1, f'{key}: missing or duplicated'
        assert p.items[key][0][0], f'{key}: outside head'
    assert 'keywords' not in p.items, 'keywords meta must not be used'
    robots_content = p.items['robots'][0][1].get('content', '').lower()
    assert 'nosourceinfo' not in robots_content, 'nosourceinfo must not be used'
    assert p.h1 == 1, 'H1: expected exactly one'
    title_text = p.title_text.strip()
    description = p.items['description'][0][1]['content']
    assert title_text != description, 'title and description must not be identical'
    assert description == editorial['description'] and 0 < len(description) <= 150
    assert description.endswith(('.', '!', '?')), 'description: incomplete sentence'
    assert p.items['canonical'][0][1]['href'] == editorial['url']
    assert p.items['og:url'][0][1]['content'] == editorial['url']
    assert p.items['og:title'][0][1]['content'] == editorial['title']
    assert p.items['og:description'][0][1]['content'] == description
    assert p.items['twitter:title'][0][1]['content'] == editorial['title']
    assert p.items['twitter:description'][0][1]['content'] == description
    og_image = p.items['og:image'][0][1]['content']
    tw_image = p.items['twitter:image'][0][1]['content']
    assert og_image == tw_image, 'og:image and twitter:image mismatch'
    assert og_image.startswith('https://'), f'og:image must be absolute HTTPS URL: {og_image}'
    assert urlsplit(og_image).path.lower().endswith(RASTER_EXTENSIONS), f'og:image must be raster: {og_image}'
    for rel, entries in p.link_rels.items():
        assert len(entries) <= 1, f'duplicate favicon rel={rel}'
        assert all(in_head for in_head, _ in entries), f'favicon rel={rel} outside head'
        for _, attrs in entries:
            assert attrs.get('type') != 'image/svg+xml' and not attrs.get('href', '').lower().endswith('.svg'), 'SVG favicon link disallowed'
    if editorial.get('h1_topic'):
        assert html.escape(editorial['h1_topic']) in re.search(r'<h1>(.*?)</h1>', page, re.S)[1]
    assert 'data-date-kind="updated"' in page
