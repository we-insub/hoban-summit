import copy
import html
import json
import unittest
from pathlib import Path
from urllib.robotparser import RobotFileParser
from page_contract import (
    ALLOWED_AI_BOTS,
    ALLOWED_SEARCH_BOTS,
    BLOCKED_SCRAPER_BOTS,
    NOTO_SANS_KR_HREF,
    apply_contract,
    load_dates,
    render_404_html,
    render_redirects,
    render_robots_txt,
    verify_contract,
)

ROOT = Path(__file__).resolve().parents[1]


class PageContractTests(unittest.TestCase):
    def setUp(self):
        self.editorial = json.loads((ROOT/'concepts/editorial/01.json').read_text(encoding='utf-8'))
        self.page = (ROOT/'concepts/01/index.html').read_text(encoding='utf-8')

    def test_duplicate_and_body_metadata_are_rejected(self):
        for bad in [
            self.page.replace('</head>', '<meta name="description" content="duplicate"></head>'),
            self.page.replace('<meta name="robots" content="noindex,follow">', '').replace('</body>', '<meta name="robots" content="noindex,follow"></body>'),
            self.page.replace('rel="canonical"', 'rel="alternate"'),
            self.page.replace('</head>', '<meta name="keywords" content="a,b"></head>'),
            self.page.replace('content="noindex,follow"', 'content="noindex,follow,nosourceinfo"'),
            self.page.replace('</head>', '<link rel="icon" href="/favicon2.png"></head>'),
            self.page.replace('rendered-exterior-01-1768.webp', 'branding/favicon.svg'),
            self.page.replace(f'<title>{self.editorial["title"]}</title>', f'<title>{self.editorial["description"]}</title>'),
        ]:
            with self.subTest(page=bad[:60]), self.assertRaises(AssertionError):
                verify_contract(bad, self.editorial)

    def test_global_update_date_does_not_refresh_evidence_or_publication(self):
        template = '<html><head><title>테스트 제목 28자 이상 호반써밋 첨단3지구</title><meta name="description" content="테스트 설명입니다."></head><body><h1>단지명</h1><p>확인일 2026.10.07 · 2026년 6월 5일 공고 · 2028년 9월 입주 예정 · 494,000,000원</p><footer></footer></body></html>'
        dates = load_dates()
        before = apply_contract(template, self.editorial, dates)
        previous_date = dates['page_updated_at']
        dates = copy.deepcopy(dates); dates['page_updated_at'] = '2026-10-20'
        after = apply_contract(template, self.editorial, dates)
        self.assertIn('datetime="2026-10-20"', after)
        self.assertIn('data-date-kind="record" datetime="2026-10-07"', after)
        self.assertEqual(before.replace(previous_date,'2026-10-20').replace(previous_date.replace('-','.'),'2026.10.20'), after)
        self.assertNotIn('운영 배포일', after)

    def test_robots_txt_404_and_redirects(self):
        origin = 'https://mohamoa-cheomdan.com'
        robots = render_robots_txt(origin, publish=True)
        rp = RobotFileParser()
        rp.parse(robots.splitlines())
        for bot in ALLOWED_SEARCH_BOTS + ALLOWED_AI_BOTS:
            self.assertTrue(rp.can_fetch(bot, origin + '/'))
            self.assertTrue(rp.can_fetch(bot, origin + '/favicon.ico'))
        for bot in BLOCKED_SCRAPER_BOTS:
            self.assertFalse(rp.can_fetch(bot, origin + '/'))
        self.assertIn('Sitemap: https://mohamoa-cheomdan.com/sitemap.xml', robots)

        html_404 = render_404_html()
        self.assertEqual(html_404.count('<title>'), 1)
        self.assertIn('noindex, nofollow', html_404)
        self.assertNotRegex(html_404, r'(?<!no)index')
        self.assertIn(NOTO_SANS_KR_HREF, html_404)
        self.assertIn(NOTO_SANS_KR_HREF, html.unescape(self.page))

        redir = render_redirects(origin)
        self.assertIn('http://mohamoa-cheomdan.com/* https://mohamoa-cheomdan.com/:splat 301!', redir)
        self.assertIn('http://www.mohamoa-cheomdan.com/* https://mohamoa-cheomdan.com/:splat 301!', redir)
        self.assertIn('https://www.mohamoa-cheomdan.com/* https://mohamoa-cheomdan.com/:splat 301!', redir)


if __name__ == '__main__':
    unittest.main()
