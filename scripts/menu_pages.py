"""Static menu-page split. Reads authored content; keeps shared booking assets intact."""
import copy
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.sax.saxutils import escape
from bs4 import BeautifulSoup
from fact_tables import (
    factcheck_box,
    inline_cta_html,
    price_per_pyeong_table,
    tldr_box,
    tool_ssr_html,
)
from page_contract import (
    SAME_AS_URLS,
    load_dates,
    load_verification,
    render_404_html,
    render_llms_txt,
    render_redirects,
    render_robots_txt,
    render_rss_xml,
    robots_meta_tags,
    route_og_image,
    site_name,
)
from site_branding import copy_root_favicon, favicon_links

ROOT = Path(__file__).resolve().parents[1]


def soup(s):
    return BeautifulSoup(s, 'html.parser')


def fragment(s):
    return soup(s)


def _minify_css(text):
    text = re.sub(r'/\*[\s\S]*?\*/', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s*([{}:;,])\s*', r'\1', text)
    return text.strip()


def split_version(ident, publish=False):
    conf = json.loads((ROOT / f'concepts/routes/{ident}.json').read_text(encoding='utf-8'))
    if not publish:
        assert conf['mode'] == 'local-preview', 'Publishing requires a separate reviewed release'
    editorial = json.loads((ROOT / f'concepts/editorial/{ident}.json').read_text(encoding='utf-8'))
    tools = json.loads((ROOT / 'concepts/tools-pages.json').read_text(encoding='utf-8'))
    tool_copy = json.loads((ROOT / 'concepts/tools-copy.json').read_text(encoding='utf-8'))[ident]
    guides = json.loads((ROOT / 'concepts/guides.json').read_text(encoding='utf-8')).get(ident, [])
    voice_mode = json.loads((ROOT / 'concepts/voice.json').read_text(encoding='utf-8'))[ident]
    voice_pairs = json.loads((ROOT / 'concepts/voice-strings.json').read_text(encoding='utf-8'))['pairs']
    voice_to_soft = json.loads((ROOT / 'concepts/voice-strings.json').read_text(encoding='utf-8'))['formal_to_soft']
    dates = load_dates()
    updated_at = dates['page_updated_at']
    brand = site_name(ident)
    data = json.loads((ROOT / 'concepts/source-data.json').read_text(encoding='utf-8'))

    def voice(html_str):
        if voice_mode == 'formal':
            for soft, formal in voice_pairs:
                html_str = html_str.replace(soft, formal)
        else:
            for formal, soft in voice_to_soft:
                html_str = html_str.replace(formal, soft)
        return html_str

    placement = json.loads((ROOT / 'concepts/audio-placement.json').read_text(encoding='utf-8'))
    for _k, _sites in placement.items():
        if _k != '_note' and ident not in _sites:
            editorial['sections'][_k].pop('audio', None)
    for t in tools['pages']:
        t.update(tool_copy[t['tool']])
    editorial['sections']['calculator'] = json.loads((ROOT / 'concepts/calculator-page.json').read_text(encoding='utf-8'))
    editorial['sections']['calculator'].update({
        k: v
        for k, v in json.loads((ROOT / 'concepts/calculator-copy.json').read_text(encoding='utf-8'))[ident].items()
        if k in ('intro', 'question', 'answer')
    })
    from sale_content import REFS
    REFS['calculator'] = REFS['cost']
    pages = conf['pages']
    origin = conf['public_origin']
    routes = {p['section']: p for p in pages}

    for folder, base in [(ROOT / f'concepts/{ident}', f'/concepts/{ident}/'), (ROOT / f'dist/hoban/{ident}', '/')]:
        original = soup((folder / 'index.html').read_text(encoding='utf-8'))
        sections = {k: copy.deepcopy(original.select_one('section#' + ('cost' if k == 'calculator' else k))) for k in routes}
        hero_el = original.select_one('img.hero-image')
        hero_asset = Path(urlsplit(hero_el['src']).path).name if hero_el and hero_el.get('src') else None
        for key, sec in sections.items():
            assert sec is not None, key
        enriched = bool(editorial.get('enrichment_revision'))
        asset_base = '/concepts/assets/' if base != '/' else '/assets/'
        if enriched:
            from enrich_menu_content import augment
            for k in editorial['sections']:
                if k != 'calculator':
                    augment(sections[k], editorial['sections'][k], k, asset_base)
        # Keep published prices and interactive estimates on separate pages.
        calc = sections['calculator']
        calc['id'] = 'calculator'
        inner = calc.select_one('.calc-inner')
        for el in list(inner.children):
            if getattr(el, 'name', None) and not (
                el.has_attr('class') and any(c in el['class'] for c in ['section-heading', 'section-answer', 'calc-tabs', 'calc-panel'])
            ):
                el.decompose()
        if enriched:
            from enrich_menu_content import replace_calculator
            replace_calculator(calc, asset_base, editorial['sections']['cost'])
        model = editorial['sections']['calculator']
        calc.select_one('.section-answer h3').string = model['question']
        calc.select_one('.section-answer > p').string = model['answer']
        from calc_summary import summary_html
        calc.select_one('.section-answer').insert_after(
            fragment(summary_html(ident, json.loads((ROOT / 'concepts/calculator-summary-copy.json').read_text(encoding='utf-8'))[ident]))
        )
        for el in sections['cost'].select('.calc-tabs, .calc-panel'):
            el.decompose()
        sections['cost'].select_one('.calc-inner').append(
            fragment('<p><a class="editorial-link" href="' + base + 'calculator/">분양계산기로 필요 자금 계산하기 ↗</a></p>')
        )
        # P1: Add price per supply pyeong & balcony expansion table on /price/
        cost_answer = sections['cost'].select_one('.section-answer')
        if cost_answer:
            cost_answer.insert_after(fragment(price_per_pyeong_table(data)))

        def absolute_attrs(doc):
            for el in doc.select('[href], [src], [srcset]'):
                for attr in ['href', 'src']:
                    val = el.get(attr)
                    if not val:
                        continue
                    if attr == 'href' and val.startswith('#') and val[1:] in routes:
                        el[attr] = base + routes[val[1:]]['slug'] + '/'
                    elif not val.startswith(('#', '/')) and not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', val):
                        el[attr] = urljoin(base, val)
                if el.get('srcset'):
                    el['srcset'] = ', '.join(
                        urljoin(base, p.strip().split()[0]) + ' ' + ' '.join(p.strip().split()[1:])
                        for p in el['srcset'].split(',')
                    )

        def shared(doc, current):
            for el in doc.select('.concept-label'):
                el.decompose()
            doc.body['class'] = doc.body.get('class', []) + ['multipage'] + (['detail-page'] if current else [])
            doc.body['data-source-variant'] = ident
            modal = doc.select_one('.reservation-modal')
            modal['class'] = [name for name in modal['class'] if name != 'is-open']
            modal['data-popup-preference-key'] = 'hoban:' + ident + ':popup-hidden-until'
            footer_el = fragment(
                '<div class="popup-dismiss"><label for="popup-hide-today"><input type="checkbox" id="popup-hide-today"><span>오늘 하루 보지 않기</span></label><button type="button" data-close-popup>닫기</button></div>'
            )
            modal.select_one('.reservation-dialog').append(footer_el)
            preference = doc.new_tag('script', src=('/concepts/popup-preference.js' if base != '/' else '/popup-preference.js'))
            doc.select_one('script[src$="concepts.js"]').insert_before(preference)

            def nav_link(href, text, active=False):
                a = doc.new_tag('a', href=href)
                a.string = text
                if active:
                    a['aria-current'] = 'page'
                return a

            for nav in doc.select('.desktop-nav, #mobile-menu'):
                nav.clear()
                mobile = nav.get('id') == 'mobile-menu'
                for p in pages:
                    if p['section'] == 'calculator':
                        items = [(base + 'calculator/', tools['cost_label'], current == 'calculator')] + [
                            (base + t['slug'] + '/', t['label'], current == t['tool']) for t in tools['pages']
                        ]
                        open_group = any(active for _, _, active in items)
                        if mobile:
                            group = doc.new_tag('div')
                            group['class'] = ['mobile-nav-group']
                            span = doc.new_tag('span')
                            span.string = tools['label']
                            group.append(span)
                            for item in items:
                                group.append(nav_link(*item))
                        else:
                            group = doc.new_tag('div')
                            group['class'] = ['nav-dropdown']
                            trigger = doc.new_tag('button', type='button')
                            trigger['class'] = ['nav-dropdown-trigger'] + (['active'] if open_group else [])
                            trigger['aria-haspopup'] = 'true'
                            trigger['aria-expanded'] = 'false'
                            trigger.string = tools['label'] + ' ▾'
                            menu = doc.new_tag('div')
                            menu['class'] = ['nav-dropdown-menu']
                            for item in items:
                                menu.append(nav_link(*item))
                            group.append(trigger)
                            group.append(menu)
                        nav.append(group)
                        nav.append(nav_link(tools['real_transactions']['href'], tool_copy.get('realtx_label', tools['real_transactions']['label'])))
                        continue
                    nav.append(nav_link(base + p['slug'] + '/', p['label'], p['section'] == current))
                nav.append(nav_link('https://mohamoa.com/', '모하모아'))

            assets = '/concepts/assets/' if base != '/' else '/assets/'
            dialog = modal.select_one('.reservation-dialog')
            dialog['class'] = dialog.get('class', []) + ['visit-popup']
            old_title = dialog.select_one('#reservation-title')
            dialog.select_one('.modal-kicker').decompose()
            old_title.decompose()
            close_button = dialog.select_one('.modal-close').extract()
            parts = [dialog.select_one(sel).extract() for sel in ['.modal-summary', '.modal-switch', '.modal-phone-only', '.reservation-form', '.popup-dismiss']]
            dialog.clear()
            dialog.append(close_button)
            dialog.append(fragment(
                '<aside class="vp-visual"><span class="vp-kicker">이달의 핫 현장</span><div class="vp-logo">HOBAN <strong>SUMMIT</strong></div>'
                '<p class="vp-place">첨단3지구 A7·A8BL · 광주 북구 / 전남 장성</p>'
                '<h2 id="reservation-title">호반써밋 첨단3지구<br/>방문 상담 신청</h2>'
                '<p class="vp-desc">모하모아 파트너 현장 상담을 지원합니다.<br/>신청해 주시면 담당자가 전화로 방문 일정을 조율합니다.</p>'
                '<div class="vp-gift"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7M7.5 8a2.5 2.5 0 0 1 0-5A4.8 8 0 0 1 12 8a4.8 8 0 0 1 4.5-5 2.5 2.5 0 0 1 0 5"/></svg>'
                '<span><b>메가커피 아이스 아메리카노 1잔</b><small>호반써밋 현장 방문 상담 완료 시 · 1인 1회</small></span></div></aside>'
            ))
            # P0: Fix A7BL-only hardcode & add quick-consult switch button (keeps .reservation-form SHA256 intact)
            content = fragment(
                '<div class="vp-content"><p class="vp-step">방문 상담 신청</p><h3>상담받을 블록·주택형을 선택해 주세요.</h3>'
                '<label class="vp-select"><span>관심 블록 <b>선택</b></span>'
                '<select aria-label="모델하우스" data-modal-block>'
                '<option value="">A7·A8BL 전체 상담 (84·117·135형)</option>'
                '<option value="A7">A7BL · 광주 북구 월출동 (84A·84B형)</option>'
                '<option value="A8">A8BL · 전남 장성 진원면 (117A·117B·135형)</option>'
                '</select></label>'
                '<p class="vp-benefit">호반써밋 현장에서 방문 상담을 마치면 음료 혜택을 받을 수 있습니다.</p></div>'
            )
            box = content.select_one('.vp-content')
            for part in parts:
                if 'modal-switch' in (part.get('class') or []):
                    quick_btn = fragment('<button type="button" data-modal-mode="quick" aria-pressed="false">빠른 상담</button>')
                    part.append(quick_btn)
                box.append(part)
            dialog.append(content)

            bar = fragment(
                '<div class="visit-bottom-bar" role="region" aria-label="방문 상담과 방문예약">'
                '<button class="visit-bottom-close" type="button" aria-label="하단 안내 닫기">×</button>'
                f'<img class="visit-bottom-logo" src="{assets}mohamoa-mark.png" alt="" width="38" height="38">'
                '<p class="visit-bottom-text"><b data-visit-date>호반써밋 첨단3지구</b><span>모델하우스 방문 상담·예약</span></p>'
                '<button class="visit-bottom-consult" type="button" data-open-booking data-cta-pos="bottom-consult">빠른 상담</button>'
                '<button class="visit-bottom-reserve" type="button" data-open-booking data-cta-pos="bottom-reserve">방문예약하기</button></div>'
            )
            modal.insert_after(bar)
            doc.select_one('.brand')['href'] = base
            doc.select_one('.brand small').string = brand
            doc.select_one('script[src$="concepts.js"]')['src'] = '/concepts/multipage.js' if base != '/' else '/multipage.js'
            doc.head.append(doc.new_tag('link', rel='stylesheet', href=('/concepts/multipage.css' if base != '/' else '/multipage.css')))
            if current == 'calculator' or current in [t['tool'] for t in tools['pages']]:
                doc.head.append(doc.new_tag('link', rel='stylesheet', href=('/concepts/tools.css' if base != '/' else '/tools.css')))
                if current != 'calculator':
                    js = doc.new_tag('script', src=('/concepts/mohamoa-tools.js' if base != '/' else '/mohamoa-tools.js'))
                    js['defer'] = ''
                    doc.body.append(js)
            if enriched:
                doc.head.append(doc.new_tag('link', rel='stylesheet', href=('/concepts/enriched.css' if base != '/' else '/enriched.css')))
                if current == 'calculator':
                    js = doc.new_tag('script', src=('/concepts/mohamoa-calculator.js' if base != '/' else '/mohamoa-calculator.js'))
                    js['defer'] = ''
                    doc.body.append(js)

            # Footer: add /guide/ & RSS link while keeping policy links intact
            footer_links = doc.select_one('.site-footer p:nth-of-type(2)')
            if footer_links and not footer_links.select_one('a[href$="guide/"]'):
                footer_links.append(' · ')
                ga = doc.new_tag('a', href=base + 'guide/')
                ga.string = '분양 가이드'
                footer_links.append(ga)
                footer_links.append(' · ')
                ra = doc.new_tag('a', href=base + 'rss.xml')
                ra.string = 'RSS'
                footer_links.append(ra)

            for el in doc.select('a[href]'):
                if re.match(r'^https?://(www\.)?mohamoa\.com(/|$)', el['href']) and not el.find_parent('aside', class_='report-audio'):
                    el['rel'] = ['nofollow', 'noopener']
                if re.match(r'^https?://(www\.)?hobansummit-kjcd\.co\.kr(/|$)', el['href']):
                    el['rel'] = ['nofollow', 'noopener', 'noreferrer']
            absolute_attrs(doc)
            for el in doc.select('link[rel="icon"], link[rel="shortcut icon"], link[rel="apple-touch-icon"]'):
                el.decompose()
            doc.head.append(fragment(favicon_links(base if base != '/' else origin)))
            for name, val in load_verification(ident).items():
                if not doc.head.select_one(f'meta[name="{name}"]'):
                    doc.head.append(doc.new_tag('meta', attrs={'name': name, 'content': val}))

            # P2 Performance: defer all shared scripts; in dist (/), replace with single CSS/JS bundles
            if base == '/':
                for ln in doc.head.select('link[rel="stylesheet"]'):
                    href = ln.get('href', '')
                    if href.startswith('/') and not href.startswith('//'):
                        ln.decompose()
                doc.head.append(doc.new_tag('link', rel='stylesheet', href='/site-bundle.css'))
                bundle_sources = {
                    '/reservation-config.js', '/consent-policy.js', '/script.js',
                    '/budget-math.js', '/data.js', '/popup-preference.js', '/multipage.js'
                }
                first_bundle_parent = None
                for sc in list(doc.select('script')):
                    src = sc.get('src', '')
                    if src in bundle_sources:
                        first_bundle_parent = sc.parent
                        sc.decompose()
                    elif not src and 'sourceVariant' in (sc.string or ''):
                        sc.string = f'window.RESERVATION_CONFIG=window.RESERVATION_CONFIG||{{}};window.RESERVATION_CONFIG.sourceVariant="{ident}";'
                if first_bundle_parent:
                    bs = doc.new_tag('script', src='/site-bundle.js')
                    bs['defer'] = ''
                    doc.body.append(bs)
            else:
                for sc in doc.select('script'):
                    src = sc.get('src', '')
                    if src:
                        sc['defer'] = ''
                    elif 'sourceVariant' in (sc.string or ''):
                        sc.string = f'window.RESERVATION_CONFIG=window.RESERVATION_CONFIG||{{}};window.RESERVATION_CONFIG.sourceVariant="{ident}";'

        def metadata(doc, title, desc, url, h1, faqs, route_key=None, tool_label=None, article_meta=None):
            doc.title.string = title
            doc.select_one('meta[name="description"]')['content'] = desc
            for el in doc.select('link[rel="canonical"], link[rel="alternate"][type="application/rss+xml"], meta[name="keywords"], meta[name="robots"], meta[name="googlebot"], meta[property^="og:"], meta[name^="twitter:"], script[type="application/ld+json"]'):
                el.decompose()
            doc.head.append(fragment(robots_meta_tags(publish=publish)))
            doc.head.append(doc.new_tag('link', rel='canonical', href=url))
            doc.head.append(doc.new_tag('link', rel='alternate', type='application/rss+xml', title=brand, href=origin + '/rss.xml'))
            img_file, img_alt = route_og_image(ident, route_key, hero_asset)
            img_url = origin + '/assets/' + img_file
            for prop, val in [
                ('og:type', 'article' if article_meta else 'website'),
                ('og:locale', 'ko_KR'),
                ('og:site_name', brand),
                ('og:title', title),
                ('og:description', desc),
                ('og:url', url),
                ('og:image', img_url),
                ('og:image:alt', img_alt),
            ]:
                doc.head.append(doc.new_tag('meta', property=prop, content=val))
            for name, val in [
                ('twitter:card', 'summary_large_image'),
                ('twitter:title', title),
                ('twitter:description', desc),
                ('twitter:image', img_url),
                ('twitter:image:alt', img_alt),
            ]:
                doc.head.append(doc.new_tag('meta', attrs={'name': name, 'content': val}))

            graph = []
            org_node = {
                '@type': 'Organization',
                '@id': origin + '/#organization',
                'name': '모하모아',
                'url': 'https://mohamoa.com/',
                'logo': {'@type': 'ImageObject', 'url': origin + '/assets/mohamoa-mark.png'},
                'contactPoint': {
                    '@type': 'ContactPoint',
                    'telephone': '+82-1600-5184',
                    'contactType': 'customer service',
                    'areaServed': 'KR',
                    'availableLanguage': 'Korean',
                },
                'sameAs': SAME_AS_URLS,
            }
            if url == origin + '/':
                graph.append({
                    '@type': 'WebSite',
                    '@id': origin + '/#website',
                    'url': origin + '/',
                    'name': brand,
                    'alternateName': '호반써밋 첨단3지구',
                    'inLanguage': 'ko-KR',
                    'publisher': org_node,
                })
            webpage = {
                '@type': 'WebPage',
                '@id': url + '#webpage',
                'url': url,
                'name': h1,
                'description': desc,
                'inLanguage': 'ko-KR',
                'datePublished': '2026-10-07',
                'dateModified': updated_at,
                'isPartOf': {'@id': origin + '/#website'},
            }
            extra_nodes = []
            if route_key == 'overview':
                place_a7 = {
                    '@type': 'Place',
                    '@id': origin + '/overview/#place-a7',
                    'additionalType': 'https://schema.org/ApartmentComplex',
                    'name': '호반써밋 첨단3지구 A7BL',
                    'description': '광주 북구 월출동 지하 1층~지상 20층 5개동 총 356세대(84A·84B형), 2028년 9월 입주 예정',
                    'address': {'@type': 'PostalAddress', 'addressRegion': '광주광역시', 'addressLocality': '북구 월출동', 'streetAddress': '첨단3지구 A7BL', 'addressCountry': 'KR'},
                }
                place_a8 = {
                    '@type': 'Place',
                    '@id': origin + '/overview/#place-a8',
                    'additionalType': 'https://schema.org/ApartmentComplex',
                    'name': '호반써밋 첨단3지구 A8BL',
                    'description': '전남 장성군 진원면 지하 1층~지상 18~20층 6개동 총 449세대(117A·117B·135형), 2028년 10월 입주 예정',
                    'address': {'@type': 'PostalAddress', 'addressRegion': '전라남도', 'addressLocality': '장성군 진원면', 'streetAddress': '첨단3지구 A8BL', 'addressCountry': 'KR'},
                }
                webpage['about'] = [{'@id': place_a7['@id']}, {'@id': place_a8['@id']}]
                extra_nodes.extend([place_a7, place_a8])
            elif route_key == 'directions':
                place_mh = {
                    '@type': 'Place',
                    '@id': origin + '/visit/#modelhouse',
                    'name': '호반써밋 첨단3지구 모델하우스',
                    'address': {'@type': 'PostalAddress', 'addressRegion': '광주광역시', 'addressLocality': '서구', 'streetAddress': '마륵동 164-11', 'addressCountry': 'KR'},
                }
                webpage['about'] = {'@id': place_mh['@id']}
                extra_nodes.append(place_mh)
            elif route_key in ('calculator', 'pyeong', 'score', 'loan'):
                extra_nodes.append({
                    '@type': 'SoftwareApplication',
                    '@id': url + '#app',
                    'name': h1,
                    'url': url,
                    'applicationCategory': 'FinanceApplication',
                    'operatingSystem': 'Web',
                    'inLanguage': 'ko-KR',
                    'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'KRW'},
                })
            if article_meta:
                extra_nodes.append({
                    '@type': 'Article',
                    '@id': url + '#article',
                    'headline': h1,
                    'description': desc,
                    'datePublished': article_meta['published_at'],
                    'dateModified': updated_at,
                    'inLanguage': 'ko-KR',
                    'mainEntityOfPage': {'@id': url + '#webpage'},
                    'author': {'@type': 'Organization', 'name': '모하모아', 'url': 'https://mohamoa.com/'},
                    'publisher': {'@type': 'Organization', 'name': '모하모아', 'url': 'https://mohamoa.com/'},
                })
            graph.append(webpage)
            graph.extend(extra_nodes)
            crumbs = [{'@type': 'ListItem', 'position': 1, 'name': '호반써밋 첨단3지구', 'item': origin + '/'}]
            if tool_label:
                crumbs.append({'@type': 'ListItem', 'position': 2, 'name': '분양계산기', 'item': origin + '/calculator/'})
                crumbs.append({'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url})
            elif article_meta:
                crumbs.append({'@type': 'ListItem', 'position': 2, 'name': '분양 가이드', 'item': origin + '/guide/'})
                crumbs.append({'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url})
            elif url != origin + '/':
                crumbs.append({'@type': 'ListItem', 'position': 2, 'name': h1, 'item': url})
            graph.append({'@type': 'BreadcrumbList', 'itemListElement': crumbs})
            if faqs:
                graph.append({
                    '@type': 'FAQPage',
                    'mainEntity': [
                        {'@type': 'Question', 'name': f['question'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['answer']}}
                        for f in faqs
                    ],
                })
            tag = doc.new_tag('script', type='application/ld+json')
            tag.string = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
            doc.head.append(tag)

        def faq(doc, items):
            sec = doc.new_tag('section', id='faq')
            sec['class'] = ['section-wrap', 'page-faq']
            h = doc.new_tag('h2')
            h.string = '자주 묻는 질문'
            sec.append(h)
            for idx, f in enumerate(items):
                d = doc.new_tag('details')
                if idx < 3:
                    d['open'] = ''
                summary = doc.new_tag('summary')
                summary.string = f['question']
                d.append(summary)
                p = doc.new_tag('p')
                p.string = f['answer']
                d.append(p)
                for path in f.get('refs', []):
                    a = doc.new_tag('a', href='https://hobansummit-kjcd.co.kr/' + path, target='_blank', rel='noopener noreferrer nofollow')
                    a['aria-label'] = f['question'] + ' — 공식 자료 보기 (' + path + ')'
                    a.string = '공식 자료 보기 ↗'
                    d.append(a)
                sec.append(d)
            return sec

        def related_section(doc, links):
            related = doc.new_tag('section')
            related['class'] = ['section-wrap', 'related-pages']
            h = doc.new_tag('h2')
            h.string = '이런 페이지도 있어요'
            related.append(h)
            for href, label_txt in links:
                a = doc.new_tag('a', href=href)
                a.string = label_txt + ' ↗'
                related.append(a)
            return related

        # 1. Home page
        home = copy.deepcopy(original)
        for key in routes:
            old = home.select_one('#' + key)
            m = editorial['sections'][key]
            block = home.new_tag('section', id=key)
            block['class'] = ['section-wrap', 'route-summary']
            h = home.new_tag('h2')
            h.string = routes[key]['label']
            block.append(h)
            p = home.new_tag('p')
            p.string = m['answer']
            block.append(p)
            a = home.new_tag('a', href=base + routes[key]['slug'] + '/')
            a['class'] = ['editorial-link']
            a.string = routes[key]['label'] + ' 자세히 보기 ↗'
            block.append(a)
            if old:
                old.replace_with(block)
            else:
                home.select_one('#cost').insert_after(block)
        home_faq = home.select_one('#faq')
        if home_faq:
            for idx, d in enumerate(home_faq.select('details')):
                if idx < 3:
                    d['open'] = ''
            home_faq.insert_before(fragment(inline_cta_html('overview', ident, voice_mode)))
        shared(home, None)
        faqs = [{'question': editorial['question'], 'answer': editorial['answer']}] + editorial['faqs']
        home_h1 = editorial.get('home_h1', '호반써밋 첨단3지구')
        home.select_one('h1').string = home_h1
        metadata(home, editorial['title'], editorial['description'], origin + '/', home_h1, faqs, route_key=None)
        (folder / 'index.html').write_text(voice(str(home)), encoding='utf-8')

        # 2. 8 static detail pages
        for p in pages:
            key = p['section']
            m = editorial['sections'][key]
            doc = copy.deepcopy(original)
            main = doc.select_one('main#content')
            main.clear()
            header = doc.new_tag('header')
            header['class'] = ['detail-header', 'section-wrap']
            bc = doc.new_tag('nav', attrs={'aria-label': '현재 위치'})
            a = doc.new_tag('a', href=base)
            a.string = '호반써밋 첨단3지구'
            bc.append(a)
            bc.append(' / ' + p['label'])
            header.append(bc)
            h = doc.new_tag('h1')
            h.string = p['h1']
            header.append(h)
            lead = doc.new_tag('p')
            lead.string = (
                '주택형별 공급금액과 납부 조건을 정리했어요. 가진 현금과 대출을 넣어 필요한 돈을 계산하고 싶다면 분양계산기가 있어요.'
                if key == 'cost' else m['intro']
            )
            header.append(lead)
            main.append(header)

            # P2 AEO: 30-sec TL;DR summary box right under H1
            tldr_markup = tldr_box(key, data, voice_mode)
            if tldr_markup:
                main.append(fragment(tldr_markup))

            content = copy.deepcopy(sections[key])
            content.select_one('.section-heading').decompose()
            content.select_one('.section-answer h3').name = 'h2'
            main.append(content)

            if key in ('overview', 'location'):
                main.append(fragment(factcheck_box(voice_mode)))

            # P0: Contextual inline CPA CTA
            main.append(fragment(inline_cta_html(key, ident, voice_mode)))

            paths = {path.split('#')[0] for path, _ in REFS[key]}
            relevant = [f for f in editorial['faqs'] if any(ref.split('#')[0] in paths for ref in f.get('refs', []))]
            p_faqs = [{'question': m['question'], 'answer': m['answer']}] + m.get('page_faqs', []) + relevant
            p_faqs = list({f['question']: f for f in p_faqs}.values())
            main.append(faq(doc, p_faqs))
            source = copy.deepcopy(original.select_one('#sources'))
            main.append(source)
            rel_links = [(base + other['slug'] + '/', other['label']) for other in pages if other != p] + [(base + 'guide/', '분양 가이드')]
            main.append(related_section(doc, rel_links))
            shared(doc, key)
            metadata(doc, p['title'], p['description'], origin + '/' + p['slug'] + '/', p['h1'], p_faqs, route_key=key)
            dest = folder / p['slug']
            dest.mkdir(exist_ok=True)
            (dest / 'index.html').write_text(voice(str(doc)), encoding='utf-8')

        # 3. 3 calculator tool pages (with SSR reference tables + inline CTA)
        for t in tools['pages']:
            doc = copy.deepcopy(original)
            main = doc.select_one('main#content')
            main.clear()
            header = doc.new_tag('header')
            header['class'] = ['detail-header', 'section-wrap']
            bc = doc.new_tag('nav', attrs={'aria-label': '현재 위치'})
            a = doc.new_tag('a', href=base)
            a.string = '호반써밋 첨단3지구'
            bc.append(a)
            bc.append(' / ' + tools['label'] + ' / ' + t['label'])
            header.append(bc)
            h = doc.new_tag('h1')
            h.string = t['h1']
            header.append(h)
            lead = doc.new_tag('p')
            lead.string = t['intro']
            header.append(lead)
            main.append(header)

            tool_section = fragment(
                '<section class="section-wrap tool-section" id="' + t['tool'] + '-tool">'
                '<h2 class="sr-only">' + t['label'] + '</h2>'
                '<div data-tool="' + t['tool'] + '"' + (' data-areas="' + t['areas'] + '"' if t.get('areas') else '') + '></div>'
                '<noscript><p>입력형 계산기 UI는 자바스크립트가 켜져 있어야 움직이지만, 아래 기준표는 그대로 확인하실 수 있습니다.</p></noscript>'
                + tool_ssr_html(t['tool'], ident, data, voice_mode)
                + '</section>'
            )
            main.append(tool_section)
            main.append(fragment(inline_cta_html(t['tool'], ident, voice_mode)))
            main.append(faq(doc, t['faqs']))
            rel_links = (
                [(base + 'calculator/', tools['cost_label'])]
                + [(base + o['slug'] + '/', o['label']) for o in tools['pages'] if o is not t]
                + [(base + 'price/', '분양가'), (base + 'visit/', '오시는 길'), (base + 'guide/', '분양 가이드')]
            )
            main.append(related_section(doc, rel_links))
            shared(doc, t['tool'])
            metadata(doc, t['title'], t['description'], origin + '/' + t['slug'] + '/', t['h1'], t['faqs'], route_key=t['tool'], tool_label=t['label'])
            dest = folder / t['slug']
            dest.mkdir(exist_ok=True)
            (dest / 'index.html').write_text(voice(str(doc)), encoding='utf-8')

        # 4. P3 Guide archive (/guide/) + 2 unique articles (/guide/<slug>/)
        guide_dir = folder / 'guide'
        guide_dir.mkdir(exist_ok=True)
        g_index_title = f'호반써밋 첨단3지구 분양 가이드 · 팩트체크 | {brand}'
        g_index_h1 = f'호반써밋 첨단3지구 분양 가이드 — {editorial.get("reader", "핵심 분석")}'
        g_index_desc = f'{brand}에서 2026년 6월 5일 모집공고와 실거주 조건을 기준으로 정리한 호반써밋 첨단3지구 심층 분석 가이드 모음입니다.'
        g_doc = copy.deepcopy(original)
        g_main = g_doc.select_one('main#content')
        g_main.clear()
        gh = g_doc.new_tag('header')
        gh['class'] = ['detail-header', 'section-wrap']
        gbc = g_doc.new_tag('nav', attrs={'aria-label': '현재 위치'})
        ga = g_doc.new_tag('a', href=base)
        ga.string = '호반써밋 첨단3지구'
        gbc.append(ga)
        gbc.append(' / 분양 가이드')
        gh.append(gbc)
        gh1 = g_doc.new_tag('h1')
        gh1.string = g_index_h1
        gh.append(gh1)
        gp = g_doc.new_tag('p')
        gp.string = g_index_desc
        gh.append(gp)
        g_main.append(gh)
        cards_html = ''.join(
            f'<article class="guide-card">'
            f'<span class="guide-meta">기준일 {g["published_at"]} · 공고 팩트 분석</span>'
            f'<h2><a href="{base}guide/{g["slug"]}/">{escape(g["title"])}</a></h2>'
            f'<p>{escape(g["summary"])}</p>'
            f'<a class="editorial-link" href="{base}guide/{g["slug"]}/">자세히 읽기 ↗</a>'
            f'</article>'
            for g in guides
        )
        g_main.append(fragment(f'<section class="section-wrap"><div class="guide-list">{cards_html}</div></section>'))
        g_main.append(fragment(inline_cta_html('guide', ident, voice_mode)))
        g_main.append(related_section(g_doc, [(base + p['slug'] + '/', p['label']) for p in pages[:4]] + [(base + 'calculator/', '비용 계산기')]))
        shared(g_doc, 'guide')
        metadata(g_doc, g_index_title, g_index_desc, origin + '/guide/', g_index_h1, [], route_key='overview')
        (guide_dir / 'index.html').write_text(voice(str(g_doc)), encoding='utf-8')

        for g in guides:
            adoc = copy.deepcopy(original)
            amain = adoc.select_one('main#content')
            amain.clear()
            ah = adoc.new_tag('header')
            ah['class'] = ['detail-header', 'section-wrap']
            abc = adoc.new_tag('nav', attrs={'aria-label': '현재 위치'})
            a1 = adoc.new_tag('a', href=base)
            a1.string = '호반써밋 첨단3지구'
            abc.append(a1)
            abc.append(' / ')
            a2 = adoc.new_tag('a', href=base + 'guide/')
            a2.string = '분양 가이드'
            abc.append(a2)
            abc.append(' / ' + g['title'])
            ah.append(abc)
            ah1 = adoc.new_tag('h1')
            ah1.string = g['h1']
            ah.append(ah1)
            ap = adoc.new_tag('p')
            ap.string = g['description']
            ah.append(ap)
            amain.append(ah)

            body_secs = ''.join(
                '<section class="guide-article-section"><h2>' + escape(s['heading']) + '</h2>'
                + ''.join('<p>' + escape(pr) + '</p>' for pr in s['paragraphs'])
                + '</section>'
                for s in g['sections']
            )
            art_html = (
                f'<article class="section-wrap guide-article">'
                f'<div class="guide-summary-box"><p><strong>핵심 요약:</strong> {escape(g["summary"])}</p></div>'
                + body_secs
                + f'<p class="source-note">작성 기준일 {escape(g["published_at"])} · 공식 자료: 2026.06.05 A7BL·A8BL 입주자모집공고 정정본</p>'
                + '</article>'
            )
            amain.append(fragment(art_html))
            amain.append(fragment(inline_cta_html('guide', ident, voice_mode)))
            amain.append(faq(adoc, g['faqs']))
            amain.append(copy.deepcopy(original.select_one('#sources')))
            other_guides = [(base + f'guide/{og["slug"]}/', og['title']) for og in guides if og['slug'] != g['slug']]
            amain.append(related_section(adoc, other_guides + [(base + 'guide/', '분양 가이드 목록'), (base + 'price/', '분양가'), (base + 'calculator/', '분양계산기')]))
            shared(adoc, 'guide')
            metadata(adoc, g['title'], g['description'], origin + f'/guide/{g["slug"]}/', g['h1'], g['faqs'], route_key='overview', article_meta=g)
            g_slug_dir = guide_dir / g['slug']
            g_slug_dir.mkdir(exist_ok=True)
            (g_slug_dir / 'index.html').write_text(voice(str(adoc)), encoding='utf-8')

        copy_root_favicon(folder / 'branding', folder)

        # 5. Sitemap (<lastmod>), RSS, llms.txt
        feed_items = (
            [{'url': origin + '/', 'title': editorial['title'], 'description': editorial['description'], 'published_at': updated_at}]
            + [{'url': origin + '/' + p['slug'] + '/', 'title': p['title'], 'description': p['description'], 'published_at': updated_at} for p in pages]
            + [{'url': origin + '/' + t['slug'] + '/', 'title': t['title'], 'description': t['description'], 'published_at': updated_at} for t in tools['pages']]
            + [{'url': origin + '/guide/', 'title': g_index_title, 'description': g_index_desc, 'published_at': updated_at}]
            + [{'url': origin + f'/guide/{g["slug"]}/', 'title': g['title'], 'description': g['description'], 'published_at': g['published_at']} for g in guides]
        )
        comment = '' if publish else '<!-- Local release candidate; do not submit before production noindex and live URL checks. -->\n'
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            + comment
            + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + ''.join(f'<url><loc>{escape(item["url"])}</loc><lastmod>{escape(item["published_at"])}</lastmod></url>' for item in feed_items)
            + '</urlset>\n'
        )
        (folder / 'sitemap.xml').write_text(xml, encoding='utf-8')
        (folder / 'rss.xml').write_text(render_rss_xml(origin, ident, feed_items, updated_at), encoding='utf-8')
        (folder / 'llms.txt').write_text(render_llms_txt(origin, ident, feed_items, updated_at), encoding='utf-8')

        if base == '/':
            used = ''.join(p.read_text(errors='ignore', encoding='utf-8') for p in folder.rglob('index.html'))
            for f in list((folder / 'assets' / 'audio').glob('*')) if (folder / 'assets' / 'audio').exists() else []:
                if f.name not in used:
                    f.unlink()
            for name in ['multipage.js', 'multipage.css', 'popup-preference.js', 'tools.css', 'mohamoa-tools.js'] + (
                ['enriched.css', 'mohamoa-calculator.js'] if enriched else []
            ):
                shutil.copy2(ROOT / 'concepts' / name, folder / name)
            # P2 Performance: generate merged site-bundle.css and site-bundle.js in dist root
            css_parts = [ROOT / 'styles.css', ROOT / 'concepts/concepts.css', ROOT / 'concepts/variants.css', ROOT / 'concepts/multipage.css', ROOT / 'concepts/tools.css']
            if enriched:
                css_parts.append(ROOT / 'concepts/enriched.css')
            bundle_css = '\n'.join(_minify_css(cp.read_text(encoding='utf-8')) for cp in css_parts if cp.exists())
            (folder / 'site-bundle.css').write_text(bundle_css, encoding='utf-8')

            js_parts = [
                ROOT / 'concepts/reservation-config.js',
                ROOT / 'concepts/consent-policy.js',
                ROOT / 'script.js',
                ROOT / 'concepts/budget-math.js',
                ROOT / 'concepts/data.js',
                ROOT / 'concepts/popup-preference.js',
                ROOT / 'concepts/multipage.js',
            ]
            bundle_js = ';\n'.join(jp.read_text(encoding='utf-8').strip() for jp in js_parts if jp.exists())
            (folder / 'site-bundle.js').write_text(bundle_js + '\n', encoding='utf-8')

            (folder / 'robots.txt').write_text(render_robots_txt(origin, publish=publish), encoding='utf-8')
            (folder / '404.html').write_text(render_404_html(), encoding='utf-8')
            (folder / '_redirects').write_text(render_redirects(origin), encoding='utf-8')

    print(f'{ident}: home + 8 details + 3 tools + 3 guide pages (15 URLs), RSS, llms.txt, and CSS/JS bundles built')

    # Keep the brief generated from the same route/editorial source as the pages.
    brief = ROOT / f'concepts/{ident}/PROJECT.md'
    text = brief.read_text(encoding='utf-8') + '''
## 2026-10-21 메뉴별 페이지 분리 — 로컬 메뉴별 시안

이 절이 앞선 단일 URL·앵커·로컬 canonical 해당 없음 기록보다 우선한다. 메인은 요약과 상세 진입 링크, 각 상세는 해당 주제의 원고·질문·표·공식 도면·FAQ를 제공한다. 기존 첫 답·공식 사실은 보존한다. canonical은 아래 실제 소유 도메인의 예정 상세 URL이며 로컬은 noindex를 유지한다. 운영 배포·색인 요청은 미실행이다.

| 메뉴 | 예정 canonical | title | H1 | 메타 설명 |
|---|---|---|---|---|
'''
    for p in pages:
        text += '| ' + p['label'] + ' | ' + origin + '/' + p['slug'] + '/ | ' + p['title'].replace('|', '\\|') + ' | ' + p['h1'].replace('|', '\\|') + ' | ' + p['description'].replace('|', '\\|') + ' |\n'
    text += '\n## 상세별 질문·근거·검색 의도\n\n'
    for p in pages:
        m = editorial['sections'][p['section']]
        text += '### ' + p['label'] + '\n\n- URL: ' + origin + '/' + p['slug'] + '/\n- 독자 질문: ' + m['question'] + '\n- 직접 답: ' + m['answer'] + '\n- 근거: ' + ' / '.join('https://hobansummit-kjcd.co.kr/' + path for path, _ in REFS[p['section']]) + '\n- 사실 확인일: 2026-10-07. 페이지 구조 수정일: 2026-10-21. 날짜를 새 사실 조사로 바꾸지 않았다.\n- 검색 표현: ' + p['h1'] + ' — ' + p['search_status'] + '\n- 보완 링크: 같은 사이트의 다른 상세 및 홈으로 실제 HTML 링크 제공.\n\n'
    if editorial.get('enrichment_revision'):
        text += '\n## 본문 자료 보강 2026-10-22\n\n공식 재확인 자료: ../research/20261021/manifest.json 및 원문 PDF. 모하모아 리포트 전문·음성: 같은 조사 폴더의 mohamoa-reports-full.json, mohamoa-audio-full.json. 각 sections.details/page_faqs/audio에 원문과 적용 근거를 보존한다. 가격·확장비는 공고 당시 값이며 현재 판매 조건은 아니다. 공통 계산기는 Mohamoa 원본에서 이식했다. 공개·색인·Git push 미실행.\n\n'
    if editorial.get('copy_review_revision'):
        text += '\n## 2026-10-22 한국어 본문·메타 실독 수정\n\n시로코·경복궁 전문과 기존 분양 지침을 대조해 본문·FAQ·제목·메타를 자연화했다. 담당별 실독·before/after는 ../research/20261022-natural-korean/review-*.md, 최종 SHA와 HTML 검증은 changes-NN.json 및 ../../NATURAL_KOREAN_REVISION_20261022.md를 참고한다. 원문 사실·조건·음성과 예약 기능을 유지했다. 이 기록은 색인·순위·AI 인용 완료를 뜻하지 않는다. 초기 enrich_version.py 재가져오기로 검토한 원고를 덮어쓰지 않는다.\n\n'
    text += '재생성·검증·원문 보관·미실행 경계는 ../../MENU_PAGE_SPLIT_PILOT.md를 참고한다.\n'
    if editorial.get('home_h1'):
        text = re.sub(r'(?m)^- H1: .*$', '- H1: ' + editorial['home_h1'], text, count=1)
        text += '\n## 2026-10-22 메인 검색 의도 정리\n\n메인 title·H1·description·OG·첫 소개를 모델하우스/분양정보 목적에 맞췄다. 상세페이지 제목·본문·URL과 예약 기능은 유지한다. 첫 소개: ' + editorial['hero_copy'] + '\n기록: ../../HOME_TITLE_REVISION_20261022.md. 로컬 noindex 유지; 운영 배포·색인 요청은 미실행.\n'
    brief.write_text(text.replace('changes-NN.json', 'changes-' + ident + '.json'), encoding='utf-8')
