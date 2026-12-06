#!/usr/bin/env python3
"""Verify the static menu routes and untouched booking contract in both bundles."""
import argparse,json,hashlib,re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
from PIL import Image
from page_contract import (
    ALLOWED_AI_BOTS,
    ALLOWED_SEARCH_BOTS,
    BLOCKED_SCRAPER_BOTS,
    NOTO_SANS_KR_HREF,
    RASTER_EXTENSIONS,
    verify_contract,
)
ROOT=Path(__file__).resolve().parents[1]
def verify(ident):
 conf=json.loads((ROOT/f'concepts/routes/{ident}.json').read_text());origin=conf['public_origin'];pages=conf['pages'];tools=json.loads((ROOT/'concepts/tools-pages.json').read_text());tool_copy=json.loads((ROOT/'concepts/tools-copy.json').read_text())[ident]
 for t in tools['pages']:
  t.update(tool_copy[t['tool']]);assert 0<len(t['description'])<=150 and len(t['faqs'])>=3,(ident,t['tool'])
 tool_slugs={t['slug']+'/':t for t in tools['pages']}
 guides=json.loads((ROOT/'concepts/guides.json').read_text(encoding='utf-8')).get(ident,[])
 guide_slugs={'guide/'}|{f'guide/{g["slug"]}/' for g in guides}
 for folder,base in [(ROOT/f'concepts/{ident}',f'/concepts/{ident}/'),(ROOT/f'dist/hoban/{ident}','/')]:
  assert Image.open(folder/'branding/favicon-96.png').size==(96,96),(folder,'favicon-96 size')
  assert Image.open(folder/'branding/apple-touch-icon.png').size==(180,180),(folder,'apple-touch-icon size')
  assert Image.open(folder/'branding/favicon.ico').ico.sizes()=={(16,16),(32,32),(48,48)},(folder,'favicon.ico sizes')
  assert (folder/'favicon.ico').exists(),(folder,'root favicon.ico missing')
  all_routes=['']+[p['slug']+'/' for p in pages]+list(tool_slugs)+['guide/']+[f'guide/{g["slug"]}/' for g in guides];titles=set();descriptions=set();popup_hashes=set()
  for route in all_routes:
   doc=BeautifulSoup((folder/route/'index.html').read_text(encoding='utf-8'),'html.parser');head=doc.head;url=origin+'/'+route
   for query in ['title','meta[name="description"]','meta[name="robots"]','link[rel="canonical"]','meta[property="og:title"]','meta[property="og:url"]']:
    assert len(head.select(query))==1,(route,query)
   assert len(doc.select('h1'))==1,(route,'H1 count')
   ids=[e['id'] for e in doc.select('[id]')];assert len(ids)==len(set(ids)),(route,'duplicate IDs')
   assert head.select_one('link[rel="canonical"]')['href']==url
   assert head.select_one('meta[property="og:url"]')['content']==url
   assert 'noindex' in head.select_one('meta[name="robots"]')['content']
   assert len(head.select('link[rel="shortcut icon"]'))==1,(route,'shortcut icon count')
   assert len(head.select('link[rel="icon"]'))==1,(route,'icon count')
   assert len(head.select('link[rel="apple-touch-icon"]'))==1,(route,'apple-touch-icon count')
   assert not head.select('link[type="image/svg+xml"]'),(route,'SVG favicon disallowed')
   assert head.select_one('link[rel="preconnect"][href="https://fonts.googleapis.com"]'),(route,'fonts.googleapis preconnect missing')
   assert head.select_one('link[rel="preconnect"][href="https://fonts.gstatic.com"]'),(route,'fonts.gstatic preconnect missing')
   assert head.select_one(f'link[rel="stylesheet"][href="{NOTO_SANS_KR_HREF}"]'),(route,'Noto Sans KR stylesheet missing')
   if base=='/':
    for rel_name in ['shortcut icon','icon','apple-touch-icon']:
     assert head.select_one(f'link[rel="{rel_name}"]')['href'].startswith(origin+'/branding/'),(route,rel_name,'absolute favicon href required')
   titles.add(doc.title.text);descriptions.add(head.select_one('meta[name="description"]')['content'])
   expected=[]
   for p in pages:
    if p['section']=='calculator':expected+=[base+'calculator/']+[base+t['slug']+'/' for t in tools['pages']]+[tools['real_transactions']['href']]
    else:expected.append(base+p['slug']+'/')
   expected.append('https://mohamoa.com/')
   profile=next(v for v in json.loads((ROOT/'concepts/version-plan.json').read_text())['versions'] if v['id']==ident)
   assert [p['section'] for p in pages if p['section'] not in ['cost','calculator']]==[k for k in profile['menu'] if k!='mohamoa'], 'existing menu order changed'
   assert [e['href'] for e in doc.select('.desktop-nav a')]==[e['href'] for e in doc.select('#mobile-menu a')]==expected
   is_tool=route in tool_slugs
   is_guide=route in guide_slugs
   if is_tool:
    t=tool_slugs[route];assert doc.h1.text==t['h1'] and doc.title.text==t['title'] and doc.select_one('[data-tool="'+t['tool']+'"]') and doc.select_one('script[src$="mohamoa-tools.js"]')
    assert doc.select_one('.ssr-ref-table'),(route,'SSR table missing on tool page')
   elif is_guide:
    assert doc.h1 and doc.select_one('.inline-cta-box'),(route,'guide heading or inline CTA missing')
   elif route:
    p=next(p for p in pages if p['slug']+'/'==route);assert doc.h1.text==p['h1'];assert doc.select_one('#'+p['section'])
    assert doc.select_one('.inline-cta-box'),(route,'inline CTA missing')
   if not is_tool and route=='calculator/':
    summary=doc.select_one('.calc-summary');assert summary,(route,'static price summary missing')
    text=summary.get_text(' ')
    for needle in ['2026.06.05','공식 분양처','발코니 확장','세금']:assert needle in text,(route,'summary notice missing',needle)
    assert len(summary.select('a[href*="gonggo"]'))>=2,(route,'summary source links')
    assert summary.select('table,.calc-summary-cards'),(route,'summary has no data')
   if not is_tool and route=='calculator/':
    if doc.select_one('#mohamoa-calculator'):
     assert len(doc.select('#mohamoa-calculator .cost-tabs button'))==4
     assert len(doc.select('#mohamoa-calculator input[readonly]'))>=3
    else:assert doc.select_one('#budget-unit') and doc.select_one('#budget-price[readonly]')
   if route=='price/':assert not doc.select_one('#budget-unit') and doc.select_one('a[href="'+base+'calculator/"]')
   editorial=json.loads((ROOT/f'concepts/editorial/{ident}.json').read_text())
   contract=dict(editorial, title=doc.title.text, description=head.select_one('meta[name="description"]')['content'], url=url)
   contract.pop('h1_topic',None);verify_contract(str(doc),contract)
   og_img=head.select_one('meta[property="og:image"]')['content']
   img_rel=urlsplit(og_img).path.lstrip('/')
   assert img_rel.lower().endswith(RASTER_EXTENSIONS),(route,og_img)
   img_file=(ROOT/'concepts'/img_rel) if base!='/' else (folder/img_rel)
   assert img_file.exists(),(route,'og:image file missing',img_file)
   assert img_file.stat().st_size>=5000,(route,'og:image too small',img_file)
   with Image.open(img_file) as im:
    w,h=im.size
    assert w>150 and h>150 and max(w/h,h/w)<=3.0,(route,'og:image dimensions',w,h)
   if route and not is_tool and not is_guide and editorial.get('enrichment_revision') and p['section']!='calculator':
    m=editorial['sections'][p['section']]
    for block in m['details']:
     for paragraph in block['paragraphs']:assert paragraph in doc.get_text(), (route,'missing full paragraph')
    placement=json.loads((ROOT/'concepts/audio-placement.json').read_text())
    if m.get('audio') and ident in placement.get(p['section'],[]):assert len(doc.select('audio source'))==2 and not doc.select_one('audio').has_attr('autoplay')
    else:assert not doc.select('audio'),(route,'audio only on assigned numbers')
   for sec in doc.select('main section'):
    assert not sec.has_attr('hidden') and 'display:none' not in (sec.get('style') or '').replace(' ','').lower(),(route,'main section hidden',sec.get('id'))
   for e in doc.select('a[href]'):
    if re.match(r'^https?://(www\.)?mohamoa\.com(/|$)',e['href']) and not e.find_parent('aside',class_='report-audio'):assert 'nofollow' in e.get('rel',[]),(route,'mohamoa link must be nofollow',e['href'])
   for e in doc.select('[href], [src]'):
    val=e.get('href') or e.get('src');parts=urlsplit(val)
    assert not val.startswith('http://'),(route,'http:// mixed content',val)
    if val.startswith('#'):assert doc.select_one('[id="'+val[1:]+'"]'),(route,val)
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',val) or parts.netloc or not parts.path:continue
    assert parts.path.startswith('/'),val
    file=ROOT/parts.path.lstrip('/') if base!='/' else folder/parts.path.lstrip('/')
    if file.is_dir():file=file/'index.html'
    assert file.exists(),(route,str(file))
   for e in head.select('meta[property^="og:"], meta[name^="twitter:"]'):
    assert not e.get('content','').startswith('http://'),(route,'http:// in social meta',e)
   popup_hashes.add(hashlib.sha256(str(doc.select_one('.reservation-modal')).encode()).hexdigest())
   assert 'window.RESERVATION_CONFIG.sourceVariant="'+ident+'";' in str(doc)
   assert doc.select_one('a[href="tel:16005184"]')
   assert doc.select_one('#popup-hide-today') and doc.select_one('[data-close-popup]')
   assert doc.select_one('.reservation-modal')['data-popup-preference-key']=='hoban:'+ident+':popup-hidden-until'
   assert not doc.select_one('.reservation-form #popup-hide-today')
   for field in ['name','phone','visitAt','privacyConsent','adultConsent','marketingConsent','phoneAdConsent','smsAdConsent']:
    # The original form is the authority for exact field names.
    if field in ['phone','visitAt']:continue
    assert doc.select_one('.reservation-form [name="'+field+'"]'),(route,field)
   graph=json.loads(head.select_one('script[type="application/ld+json"]').string)['@graph']
   g_types=[node['@type'] for node in graph]
   assert g_types.count('WebSite')==(1 if route=='' else 0),(route,'WebSite count',g_types)
   assert 'RealEstateAgent' not in g_types,(route,'RealEstateAgent disallowed')
   for node in graph:
    if node['@type']=='Organization':assert 'address' not in node,(route,'Organization address disallowed')
    if node['@type']=='WebSite' and isinstance(node.get('publisher'),dict):assert 'address' not in node['publisher'],(route,'publisher address disallowed')
   bc=next(node for node in graph if node['@type']=='BreadcrumbList')
   assert bc['itemListElement'][0]['name']=='호반써밋 첨단3지구',(route,'Breadcrumb root name')
   if route=='overview/':
    places=[node for node in graph if node['@type']=='Place']
    assert len(places)==2 and all(isinstance(pl.get('address'),dict) and pl['address'].get('@type')=='PostalAddress' for pl in places),(route,'overview PostalAddress')
   if route=='visit/':
    places=[node for node in graph if node['@type']=='Place']
    assert len(places)==1 and places[0]['address'].get('streetAddress')=='마륵동 164-11',(route,'visit PostalAddress')
   for node in graph:
    if node['@type']=='FAQPage':
     text=doc.select_one('#faq').get_text()
     for f in node['mainEntity']:
      assert f['name'] in text and f['acceptedAnswer']['text'] in text,(route,'FAQ mismatch')
      assert '호반써밋 첨단3지구' in f['name'],(route,'FAQ question missing complex name',f['name'])
  assert len(titles)==len(descriptions)==len(all_routes)
  assert len(popup_hashes)==1,'booking form must remain identical on all routes'
  sm_tree=ET.parse(folder/'sitemap.xml')
  locs=[e.text for e in sm_tree.findall('.//{*}loc')]
  lastmods=[e.text for e in sm_tree.findall('.//{*}lastmod')]
  assert set(locs)=={origin+'/'+route for route in all_routes} and len(locs)==len(all_routes)
  assert len(lastmods)==len(all_routes) and all(lastmods),(folder,'sitemap lastmod missing')
  assert (folder/'rss.xml').exists() and '<rss version="2.0"' in (folder/'rss.xml').read_text(encoding='utf-8'),(folder,'rss.xml invalid')
  assert (folder/'llms.txt').exists() and origin in (folder/'llms.txt').read_text(encoding='utf-8'),(folder,'llms.txt invalid')
  if base=='/':
   assert (folder/'site-bundle.css').exists() and (folder/'site-bundle.js').exists(),(folder,'CSS/JS bundle missing')
   rp=RobotFileParser()
   rp.parse((folder/'robots.txt').read_text().splitlines())
   for bot in ALLOWED_SEARCH_BOTS+ALLOWED_AI_BOTS:
    for path in ['/','/styles.css','/assets/location-1440.webp','/branding/favicon-96.png','/favicon.ico']:
     assert rp.can_fetch(bot,origin+path),(folder,bot,path,'must be allowed')
   for bot in BLOCKED_SCRAPER_BOTS:
    assert not rp.can_fetch(bot,origin+'/'),(folder,bot,'must be disallowed')
   d404=BeautifulSoup((folder/'404.html').read_text(),'html.parser')
   assert len(d404.select('title'))==1,(folder,'404 title count')
   r404=d404.select('meta[name="robots"]')
   assert len(r404)==1,(folder,'404 robots meta count')
   r404c=r404[0]['content'].lower()
   assert 'noindex' in r404c and 'nofollow' in r404c and not re.search(r'(?<!no)index',r404c),(folder,'404 robots content',r404c)
   host=re.sub(r'^www\.', '', urlsplit(origin).netloc)
   redir=(folder/'_redirects').read_text()
   assert f'http://{host}/*' in redir and f'http://www.{host}/*' in redir and f'https://www.{host}/*' in redir and '301!' in redir,(folder,'_redirects invalid')
  print(f'{folder}: {len(all_routes)} URLs / head metadata / canonical / H1 / menus / RSS / llms.txt / FAQ / unchanged popup passed')
 baseline=json.loads((ROOT/'references/menu-pages-20261021/booking-form-before-all.json').read_text())
 form=BeautifulSoup((ROOT/f'concepts/{ident}/index.html').read_text(),'html.parser').select_one('.reservation-form')
 assert hashlib.sha256(str(form).encode()).hexdigest()==baseline[ident], 'booking form changed'
 for css_path in [ROOT/'styles.css',ROOT/'concepts/concepts.css']:
  css_text=css_path.read_text()
  m_font=re.search(r'font-family:\s*([^;]+);',css_text)
  assert m_font and m_font.group(1).strip().startswith('"Noto Sans KR"'),(css_path,'Noto Sans KR must be first font')
 print(ident+': booking fields and consent unchanged; local preview only, no reservation submitted.')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--version',default='01');args=parser.parse_args();verify(args.version)
