#!/usr/bin/env python3
"""Build ten standalone static sites from one shared reservation implementation."""
import argparse
import html
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
esc = lambda value: html.escape(str(value), quote=True)

def build(config, production):
    ident = config['id']
    if ident not in [f'{number:02}' for number in range(1, 11)]:
        raise ValueError('Project ID must be 01–10')
    public_url = config['public_url'].rstrip('/')
    if production:
        parsed = urlsplit(public_url)
        if parsed.scheme != 'https' or not parsed.netloc or parsed.path or parsed.query or parsed.fragment:
            raise ValueError(f'{ident}: public_url must be an actual HTTPS Origin')
        if not all(config['release_checks'].values()):
            raise ValueError(f'{ident}: finish every release check before indexing')
    out = ROOT / 'dist' / ident
    out.mkdir(parents=True, exist_ok=True)
    base = (ROOT / 'index.html').read_text()
    popup = base[base.index('    <div class="reservation-modal'):base.index('    <main id="content">')]
    menu_items = [('overview','사업개요'), ('location','입지환경'), ('premium','프리미엄'), ('arrangement','단지배치'), ('types','평면타입'), ('directions','오시는 길')]
    fixed_nav = ''.join(f'<a href="#{anchor}">{label}</a>' for anchor, label in menu_items) + '<a href="https://mohamoa.com/">모하모아</a>'
    brand = ''.join(f'<span>{esc(line)}</span>' for line in config['brand_lines'])
    fact_sections = ''.join(f'<section id="{anchor}" class="article-section"><h2>{label}</h2><p>{esc(config["menu_sections"][anchor])}</p></section>' for anchor, label in menu_items)
    nav = ''.join(f'<a href="#section-{i}">{esc(section["heading"])}</a>' for i, section in enumerate(config['sections'], 1))
    sections = ''.join(f'<section id="section-{i}" class="article-section"><span class="section-number">{i:02}</span><h2>{esc(s["heading"])}</h2>'
        + ''.join(f'<p>{esc(p)}</p>' for p in s['paragraphs'])
        + ('<ul>' + ''.join(f'<li>{esc(item)}</li>' for item in s.get('checklist', [])) + '</ul>' if s.get('checklist') else '')
        + '</section>' for i, s in enumerate(config['sections'], 1))
    faq = ''.join(f'<details><summary>{esc(item["question"])}</summary><p>{esc(item["answer"])}</p></details>' for item in config['faq'])
    sources = ''.join(f'<li><a href="{esc(item["url"])}">{esc(item["label"])}</a> — {esc(item["scope"])}</li>' for item in config['sources'])
    canonical = f'<link rel="canonical" href="{esc(public_url)}/" />' if production else ''
    verification = ''.join(f'<meta name="{name}" content="{esc(config[key])}" />' for name, key in [('google-site-verification','google_verification'),('naver-site-verification','naver_verification')] if config[key])
    schema = ''
    if production:
        schema = '<script type="application/ld+json">' + json.dumps({'@context':'https://schema.org','@type':'WebPage','name':config['title'],'url':public_url+'/', 'description':config['description']}, ensure_ascii=False).replace('<','\\u003c') + '</script>'
    output = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(config['title'])}</title><meta name="description" content="{esc(config['description'])}" />
<meta name="robots" content="{'index,follow' if production else 'noindex,follow'}" />{canonical}{verification}{schema}
<link rel="stylesheet" href="styles.css" /><link rel="stylesheet" href="theme.css" /></head>
<body id="top" class="layout-{esc(config['layout'])}">
<a class="skip-link" href="#content">본문으로 건너뛰기</a>
<header class="site-header"><a class="brand" href="#top" aria-label="{esc(' '.join(config['brand_lines']))} 홈">{brand}</a>
<nav class="desktop-nav" aria-label="주요 메뉴">{fixed_nav}</nav>
<button class="menu-toggle" type="button" aria-controls="mobile-menu" aria-expanded="false"><span class="sr-only">메뉴 열기</span><i></i><i></i><i></i></button></header>
<nav id="mobile-menu" class="mobile-menu" aria-label="모바일 주요 메뉴" hidden>{fixed_nav}</nav>
{popup}
<main id="content" class="guide-main"><section class="guide-hero"><p class="guide-kicker">{esc(config['eyebrow'])}</p><h1>{esc(config['h1'])}</h1><p class="direct-answer">{esc(config['answer'])}</p><p class="publisher-note">모하모아 운영 안내 · 시행사·시공사 공식 사이트와 구분됩니다.</p></section>
<nav class="article-toc" aria-label="본문 목차">{nav}</nav><div class="article-grid">{sections}{fact_sections}</div>
<section id="questions" class="question-section"><h2>이 안내에서 자주 묻는 질문</h2>{faq}</section>
<section id="sources" class="source-section"><h2>자료와 확인 범위</h2><ul>{sources}</ul><p>{esc(config['verification_note'])}</p></section></main>
<footer class="site-footer"><div class="footer-brand">GWANGJU<br />CHAMPIONS CITY</div><p>운영: 모하모아 · 사업자등록번호 597-17-02567<br />개인정보 문의: 1555-1698</p><div class="footer-links"><a href="https://mohamoa.com/privacy">개인정보 안내</a><a href="https://mohamoa.com/">모하모아</a></div></footer>
<nav class="contact-bar" aria-label="방문 및 전화 예약"><a class="contact-action visit-action" href="https://naver.me/5kPfqK7x">방문예약</a><a class="contact-action phone-action" href="tel:16005184">전화예약</a></nav>
<button class="scroll-top" type="button" aria-label="위로 스크롤">↑</button>
<script src="reservation-config.js"></script><script src="consent-policy.js"></script><script src="script.js"></script></body></html>'''
    (out / 'index.html').write_text(output)
    for asset in ['styles.css','script.js','reservation-config.js','consent-policy.js']:
        (out / asset).write_text((ROOT / asset).read_text())
    (out / 'theme.css').write_text(f':root {{ --site-accent: {config["accent"]}; --site-paper: {config["paper"]}; }}\n' + (ROOT / 'templates' / 'variants.css').read_text())
    (out / '_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n' + ('' if production else '  X-Robots-Tag: noindex\n'))
    # Pages serves this static file for missing paths with a real 404 response.
    (out / '404.html').write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="robots" content="noindex"><title>페이지 없음</title><h1>페이지를 찾을 수 없습니다.</h1><a href="/">홈으로</a></html>')
    (out / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'Sitemap: {public_url}/sitemap.xml\n' if production else '# Preview: noindex is set in HTML and HTTP headers.\n'))
    (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + (f'<url><loc>{esc(public_url)}/</loc></url>' if production else '') + '</urlset>')
    print(f'{ident}: dist/{ident} ({"production" if production else "draft / noindex"})')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', choices=[f'{n:02}' for n in range(1,11)])
    parser.add_argument('--production', action='store_true')
    args = parser.parse_args()
    configs = [json.loads(path.read_text()) for path in sorted((ROOT / 'projects').glob('*/site.json'))]
    if len(configs) != 10:
        raise ValueError('Expected ten project configs')
    selected = [c for c in configs if not args.project or c['id'] == args.project]
    if not selected: raise ValueError('Project not found')
    for config in selected: build(config,args.production)
    if not args.production:
        links = ''.join(f'<li><a href="{c["id"]}/">{c["id"]} · {esc(c["nav_label"])}</a></li>' for c in configs)
        (ROOT/'dist'/'index.html').write_text(f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="robots" content="noindex"><title>챔피언스시티 10개 버전</title><h1>프로젝트 01–10 로컬 검토</h1><p>공통 팝업은 유지하고 본문·디자인을 비교합니다. 도메인 연결 전 초안입니다.</p><ul>{links}</ul></html>')

if __name__ == '__main__': main()
