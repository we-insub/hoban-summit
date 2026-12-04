# -*- coding: utf-8 -*-
"""Official notice fact tables, AEO TL;DR boxes, SSR tool reference tables, and inline CPA CTAs."""
import html
import math

esc = lambda x: html.escape(str(x), quote=True)

BALCONY_MAN = {'84A': 919, '84B': 1204, '117A': 1286, '117B': 1286, '135': 1415}
UNIT_HOUSEHOLDS = {'84A': 262, '84B': 94, '117A': 221, '117B': 77, '135': 151}


def _sqm_to_py(sqm):
    return sqm * 121.0 / 400.0


def _table(caption, headers, rows, cls='ssr-ref-table'):
    th = ''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)
    body = ''.join(
        '<tr>'
        + f'<th scope="row">{esc(r[0])}</th>'
        + ''.join(f'<td>{esc(c)}</td>' for c in r[1:])
        + '</tr>'
        for r in rows
    )
    return (
        f'<div class="table-scroll"><table class="{cls}">'
        f'<caption>{esc(caption)}</caption><thead><tr>{th}</tr></thead>'
        f'<tbody>{body}</tbody></table></div>'
    )


def price_per_pyeong_table(data):
    """Render published price range, balcony expansion, and calculated price per supply pyeong."""
    rows = []
    for u in data['units']:
        uid = u['id']
        sup_py = _sqm_to_py(u['supply_area'])
        exc_py = _sqm_to_py(u['exclusive_area'])
        low_man = u['prices'][0]['won'] // 10000
        base_man = u['prices'][-1]['won'] // 10000
        py_price = round(base_man / sup_py)
        bal = BALCONY_MAN[uid]
        rows.append([
            f'{u["block"]} {uid}형 ({UNIT_HOUSEHOLDS[uid]}세대)',
            f'{u["exclusive_area"]:.2f}㎡ ({exc_py:.1f}평)',
            f'{u["supply_area"]:.2f}㎡ ({sup_py:.1f}평형)',
            f'{low_man:,}만원',
            f'{base_man:,}만원',
            f'약 {py_price:,}만원',
            f'{bal:,}만원',
        ])
    return (
        '<section class="spec-block pyeong-price-block" aria-label="주택형별 평당 분양가와 확장비 요약">'
        '<h2>호반써밋 첨단3지구 주택형별 평당 분양가 · 확장비 (공고 기준)</h2>'
        '<p class="spec-lead">2026년 6월 5일 입주자모집공고의 공급금액과 공급면적을 기준으로 산출한 주택형별 평당 분양가입니다. 발코니 확장비·유상옵션·취득세는 분양가와 별도입니다.</p>'
        + _table(
            '호반써밋 첨단3지구 공고 분양가 및 공급면적 기준 평당가 (단위: 만원 · 참고 산출값)',
            ['블록·주택형', '전용면적', '공급면적(평형)', '1층 분양가', '기준층 분양가', '공급 평당가(기준층)', '발코니 확장비(선택)'],
            rows,
        )
        + '<p class="source-note">산출식: 기준층 공급금액 ÷ (공급면적 × 121 ÷ 400). 전매제한 1년 · 거주의무 없음 · 재당첨제한 10년 · 비규제지역 공공택지 분양가상한제 적용(2026.06.05 공고 기준).</p>'
        '</section>'
    )


def tldr_box(section_key, data, voice_mode='soft'):
    """Render a scannable 30-second TL;DR summary box right under H1 on core detail pages."""
    items_map = {
        'overview': [
            ('사업명 · 총 규모', '호반써밋 첨단3지구 · A7(356세대) + A8(449세대) 총 805세대'),
            ('행정구역 구분', 'A7 광주 북구 월출동 · A8 전남 장성군 진원면'),
            ('층수 · 동수', 'A7 지하1~지상20층 5개동 · A8 지하1~지상18~20층 6개동'),
            ('입주 예정월', 'A7 2028년 9월 예정 · A8 2028년 10월 예정 (공고 기준)'),
            ('규제 · 제한 기간', '비규제지역 · 분양가상한제 적용 · 전매제한 1년 · 거주의무 없음 · 재당첨제한 10년'),
            ('모델하우스 위치', '광주광역시 서구 마륵동 164-11 (10:00~17:30 · 사업지와 별도 위치)'),
        ],
        'cost': [
            ('84㎡ 기준층(A7)', '84A 5억 4,300만원(약 1,552만/평) · 84B 5억 3,700만원(약 1,535만/평)'),
            ('117·135㎡ 기준층(A8)', '117A 6억 8,900만원 · 117B 6억 8,700만원 · 135 7억 8,700만원'),
            ('납부 비율', '계약금 5%(1차 1,000만원, 잔여 30일 이내) · 중도금 60%(6회) · 잔금 35%'),
            ('발코니 확장비(별도)', '84A 919만 · 84B 1,204만 · 117A·B 1,286만 · 135 1,415만원'),
            ('중도금 대출 · 제한', '계약금 완납 후 금융기관 알선 예정 · 전매제한 1년 · 거주의무 없음'),
            ('기준 공고일', '2026년 6월 5일 모집공고 정정본 (잔여 동·호수·계약조건은 상담 확인)'),
        ],
        'types': [
            ('A7BL 공급 주택형', '84A (전용 84.9286㎡ · 262세대) · 84B (전용 84.9682㎡ · 94세대)'),
            ('A8BL 공급 주택형', '117A (117.8549㎡ · 221세대) · 117B (117.9486㎡ · 77세대) · 135 (135.9583㎡ · 151세대)'),
            ('공급면적 평형 환산', '84형 약 35.0평형 · 117A·B형 약 44.3~44.4평형 · 135형 약 50.9평형'),
            ('전용 85㎡ 기준 세금', '84A·84B(85㎡ 이하) 농어촌특별세 비과세 · 117·135(85㎡ 초과) 대상 확인'),
            ('시공 조건 유의사항', '확장형·비확장형 선택에 따라 마감재·가구 구성 차이 (계약 시 확인)'),
        ],
        'location': [
            ('사업지 행정구역', 'A7 광주 북구 월출동 · A8 전남 장성군 진원면 (학군·행정관청 별도 적용)'),
            ('현재 운영 시설', '롯데마트 첨단점 · 첨단종합병원 · 국립광주과학관 · 첨단과학국가산단'),
            ('계획 단계(미확정)', '단지 주변 초·중·고·유치원 부지 · 도시철도 2호선 2단계(가칭 역) · 연결도로'),
            ('우선공급 거주 기준', 'A7 광주·장성 1년 이상(25.06.05 이전) · A8 장성·광주 1년 이상 (공고 당시)'),
        ],
        'directions': [
            ('모델하우스 주소', '광주광역시 서구 마륵동 164-11 (사업지인 첨단3지구와 다른 위치)'),
            ('운영 시간 · 교통', '오전 10시 ~ 오후 5시 30분 · 광주 지하철 상무역 2번 출구 약 200m'),
            ('예약 방식 · 혜택', '사전 방문예약 또는 1600-5184 전화 상담 (접수 후 담당자 확정 연락)'),
            ('현장 확인 권장 사항', '잔여 동·호수 현황, 타입별 유상옵션 견적, 중도금 대출 및 계약 조건'),
        ],
        'arrangement': [
            ('A7BL 단지 구성', '701~705동 5개동 · 356세대 · 지하 1층~지상 20층 (84A·84B)'),
            ('A8BL 단지 구성', '801~806동 6개동 · 449세대 · 지하 1층~지상 18~20층 (117A·117B·135)'),
            ('배치도 확인 포인트', '동 번호별 향·출입구 동선·커뮤니티 근접성 및 저층(1~4층)·기준층 구분'),
        ],
        'premium': [
            ('가격·택지 특성', '공공택지 · 분양가상한제 적용 · 비규제지역 (전매제한 1년 · 거주의무 없음)'),
            ('A7 계획 커뮤니티', '운동시설(피트니스 등) · 작은도서관 · 주민카페 (공고 안내 기준)'),
            ('A8 계획 커뮤니티', '피트니스 · 골프연습장 · 작은도서관 · 스마트에듀센터 · 게스트하우스'),
            ('확인 필요 사항', '커뮤니티 세부 운영 방식·개방 시점·이용료는 입주 전 관리규약 확정 시 확인'),
        ],
    }
    rows = items_map.get(section_key)
    if not rows:
        return ''
    lead = '핵심 수치와 공고 조건을 30초 안에 확인할 수 있도록 정리했어요.' if voice_mode == 'soft' else '핵심 수치와 공고 조건을 30초 안에 확인하실 수 있도록 정리했습니다.'
    items_html = ''.join(f'<div class="tldr-item"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in rows)
    return (
        f'<section class="section-wrap tldr-box" aria-label="핵심 요약표">'
        f'<div class="tldr-head"><span class="tldr-badge">30초 핵심 요약 · 공고 기준</span><p>{esc(lead)}</p></div>'
        f'<dl class="tldr-grid">{items_html}</dl>'
        f'</section>'
    )


def factcheck_box(voice_mode='soft'):
    """Highlight verified official facts vs common online misinformation."""
    intro = (
        '인터넷 게시글이나 영상마다 A8블록 행정구역이나 최고 층수를 다르게 적는 경우가 많아요. 공고 원문으로 바로 확인되는 팩트만 나란히 대조했어요.'
        if voice_mode == 'soft'
        else '온라인 게시글이나 영상마다 A8블록 행정구역과 최고 층수가 다르게 표기되는 경우가 있습니다. 입주자모집공고 원문으로 확인되는 사실만 대조했습니다.'
    )
    rows = [
        ['A8블록(117·135형) 행정구역', '일부 글에서 광주 북구 월출동으로 통칭', '전라남도 장성군 진원면 (A7만 광주 북구 월출동)'],
        ['단지 최고 층수 규모', '일부 영상에서 지하2층~지상27층 표기', 'A7 지하1층~지상20층 · A8 지하1층~지상18~20층'],
        ['총 805세대의 의미', '현재 계약 가능한 분양 물량으로 오해', 'A7(356)+A8(449) 전체 공급 세대수 (잔여 물량 아님)'],
        ['전매제한 · 거주의무', '규제지역과 혼동해 장기 제한으로 오해', '비규제지역 · 전매제한 1년 · 거주의무기간 없음'],
        ['모델하우스 위치', '첨단3지구 현장 내에 있는 것으로 착각', '광주 서구 마륵동 164-11 (상무역 2번 출구 약 200m)'],
    ]
    return (
        '<section class="section-wrap factcheck-box" aria-label="공고 원문 팩트체크">'
        '<h2>온라인 오정보 vs 호반써밋 첨단3지구 공고 팩트체크</h2>'
        f'<p>{esc(intro)}</p>'
        + _table('2026.06.05 A7BL·A8BL 입주자모집공고 정정본 기준 대조', ['확인 항목', '온라인상 흔한 혼동', '공고 원문 확인 팩트'], rows)
        + '</section>'
    )


def _monthly_pmt(principal_won, annual_rate_pct, years):
    r = (annual_rate_pct / 100.0) / 12.0
    n = years * 12
    if r == 0:
        return principal_won / n
    return principal_won * r * ((1 + r) ** n) / (((1 + r) ** n) - 1)


def tool_ssr_html(tool_key, ident, data, voice_mode='soft'):
    """Render rich crawlable static reference HTML inside calculator tool pages."""
    if tool_key == 'pyeong':
        rows = []
        for u in data['units']:
            ex_py = _sqm_to_py(u['exclusive_area'])
            sup_py = _sqm_to_py(u['supply_area'])
            rows.append([
                f'{u["block"]} {u["id"]}형',
                f'{u["exclusive_area"]:.4f}㎡',
                f'{ex_py:.2f}평 (약 {ex_py:.1f}평)',
                f'{u["supply_area"]:.4f}㎡',
                f'약 {sup_py:.1f}평형',
            ])
        std_rows = [
            ['59㎡ (소형)', '약 17.8평', '약 24~25평형'],
            ['74㎡ (중소형)', '약 22.4평', '약 29~30평형'],
            ['84㎡ (국민평형)', '약 25.4평', '약 34~35평형 (호반 84A 약 35.0평형)'],
            ['102㎡ (중형)', '약 30.9평', '약 39~40평형'],
            ['117㎡ (중대형)', '약 35.4평', '약 44.3~44.4평형 (호반 A8)'],
            ['135㎡ (대형)', '약 40.8평', '약 50.9평형 (호반 A8)'],
        ]
        lead = (
            '분양 공고에는 전용면적만 숫자로 적혀 있어서 막상 몇 평대 아파트인지 감이 안 잡히기 쉬워요. 호반써밋 첨단3지구 전 타입과 주요 평형의 전용·공급 환산표를 바로 확인해 보세요.'
            if voice_mode == 'soft'
            else '입주자모집공고에는 전용면적이 ㎡로 표기되어 실제 평형대를 직관적으로 가늠하기 어렵습니다. 호반써밋 첨단3지구 전 주택형과 주요 국민평형의 환산 기준표를 함께 제공합니다.'
        )
        return (
            '<div class="ssr-tool-guide">'
            '<h2>호반써밋 첨단3지구 주택형별 평수 · 평형 환산 기준표</h2>'
            f'<p>{esc(lead)}</p>'
            + _table('공식 1평 = 400/121㎡ (약 3.3058㎡) 기준 · 2026.06.05 공고 면적 적용', ['블록·주택형', '전용면적(㎡)', '전용 평수', '공급면적(㎡)', '분양 평형(공급 기준)'], rows)
            + '<h3>주요 아파트 전용면적별 평수 참고표</h3>'
            + _table('일반 공동주택 전용면적 대비 분양 평형 환산 예시', ['전용면적', '전용 기준 평수', '일반 분양 평형(공급 기준)'], std_rows)
            + '</div>'
        )

    if tool_key == 'score':
        homeless_rows = [
            ['주택 소유(무주택 아님)', '0점', '7년 이상 ~ 8년 미만', '16점'],
            ['1년 미만', '2점', '8년 이상 ~ 9년 미만', '18점'],
            ['1년 이상 ~ 2년 미만', '4점', '9년 이상 ~ 10년 미만', '20점'],
            ['2년 이상 ~ 3년 미만', '6점', '10년 이상 ~ 11년 미만', '22점'],
            ['3년 이상 ~ 4년 미만', '8점', '11년 이상 ~ 12년 미만', '24점'],
            ['4년 이상 ~ 5년 미만', '10점', '12년 이상 ~ 13년 미만', '26점'],
            ['5년 이상 ~ 6년 미만', '12점', '13년 이상 ~ 14년 미만', '28점'],
            ['6년 이상 ~ 7년 미만', '14점', '14년 이상 ~ 15년 미만', '30점'],
            ['-', '-', '15년 이상 (만점)', '32점'],
        ]
        dep_acct_rows = [
            ['부양가족 0명 (본인만)', '5점', '청약통장 6개월 미만', '1점'],
            ['부양가족 1명', '10점', '6개월 이상 ~ 1년 미만', '2점'],
            ['부양가족 2명', '15점', '1년 이상 ~ 2년 미만', '3점'],
            ['부양가족 3명', '20점', '5년 이상 ~ 6년 미만', '7점'],
            ['부양가족 4명', '25점', '10년 이상 ~ 11년 미만', '12점'],
            ['부양가족 5명', '30점', '14년 이상 ~ 15년 미만', '16점'],
            ['부양가족 6명 이상 (만점)', '35점', '15년 이상 (만점)', '17점'],
        ]
        lead = (
            '청약 가점은 무주택기간(최대 32점) + 부양가족 수(최대 35점) + 청약통장 가입기간(최대 17점)으로 84점 만점이에요. 호반써밋 첨단3지구 A7·A8 공고 기준 우선공급 거주요건과 가점 배점표를 함께 확인하세요.'
            if voice_mode == 'soft'
            else '청약 가점은 무주택기간(최대 32점), 부양가족 수(최대 35점), 청약통장 가입기간(최대 17점)을 합산한 84점 만점 체계입니다. 호반써밋 첨단3지구 A7·A8 공고의 거주요건과 전체 배점표를 아래에 정리했습니다.'
        )
        return (
            '<div class="ssr-tool-guide">'
            '<h2>청약 가점제 84점 만점 항목별 배점표 및 공고 기준</h2>'
            f'<p>{esc(lead)}</p>'
            + _table('① 무주택기간 배점표 (최대 32점)', ['기간 구간', '점수', '기간 구간', '점수'], homeless_rows)
            + _table('② 부양가족 수(최대 35점) 및 ③ 통장 가입기간(최대 17점) 주요 구간', ['부양가족 수', '배점', '통장 가입기간', '배점'], dep_acct_rows)
            + '<p class="source-note">호반써밋 첨단3지구 공고(2026.06.05) 우선공급 기준: A7(광주·장성 1년 이상 거주) / A8(장성·광주 1년 이상 거주). 비규제지역 공공택지 민영주택으로, 실제 가점제·추첨제 비율과 선착순·잔여세대 공급 시 가점 적용 여부는 최신 공급 안내를 확인해야 합니다.</p>'
            '</div>'
        )

    # loan
    sample_units = [u for u in data['units'] if u['id'] in ('84A', '117A', '135')]
    rows = []
    for u in sample_units:
        base_won = u['prices'][-1]['won']
        base_man = base_won // 10000
        for ltv in (60, 70):
            loan_won = round(base_won * ltv / 100.0)
            loan_man = round(loan_won / 10000)
            m35 = round(_monthly_pmt(loan_won, 3.5, 30) / 10000)
            m40 = round(_monthly_pmt(loan_won, 4.0, 30) / 10000)
            m45 = round(_monthly_pmt(loan_won, 4.5, 30) / 10000)
            tot40 = round(m40 * 360 - loan_man)
            rows.append([
                f'{u["block"]} {u["id"]}형 ({base_man:,}만)',
                f'LTV {ltv}% ({loan_man:,}만원)',
                f'약 {m35:,}만원/월',
                f'약 {m40:,}만원/월',
                f'약 {m45:,}만원/월',
                f'약 {tot40:,}만원',
            ])
    lead = (
        '호반써밋 첨단3지구 대표 주택형(84A·117A·135형 기준층)을 기준으로 대출 비율(60%·70%)과 금리(3.5%·4.0%·4.5%), 30년 원리금균등 상환 시 매달 내는 원리금을 미리 계산해 둔 표예요.'
        if voice_mode == 'soft'
        else '호반써밋 첨단3지구 대표 주택형(84A·117A·135형 기준층)의 공고 분양가에 대출 비율(60%·70%)과 연 금리(3.5%·4.0%·4.5%), 30년 원리금균등 상환을 가정한 월 상환액 시뮬레이션 표입니다.'
    )
    return (
        '<div class="ssr-tool-guide">'
        '<h2>호반써밋 첨단3지구 주택형별 30년 원리금균등 월 상환액 비교표</h2>'
        f'<p>{esc(lead)}</p>'
        + _table('2026.06.05 공고 기준층 분양가 · 30년(360개월) 원리금균등 · 거치기간 0년 가정 참고표', ['주택형(기준층)', '가정 대출액', '연 3.5%', '연 4.0%', '연 4.5%', '4.0% 총이자(참고)'], rows)
        + '<p class="source-note">위 표는 금리 고정·원리금균등 30년을 가정한 산술 참고표입니다. 실제 대출 한도와 금리는 개인 소득(DSR), 신용도, 취급 시점 금융기관 심사에 따라 달라집니다.</p>'
        '</div>'
    )


def inline_cta_html(route_key, ident, voice_mode='soft'):
    """Render a contextual high-converting inline CTA box inside main content."""
    copy_map = {
        'overview': (
            'A7(84㎡) · A8(117·135㎡) 현재 계약 가능한 동·호수 확인하기',
            '공고상 805세대 중 지금 남아 있는 세대와 타입별 조건을 모하모아 담당자가 1:1로 안내해 드립니다.',
        ),
        'location': (
            '단지 주변 개발 일정과 내 생활 동선에 맞는 블록 상담받기',
            '광주 북구 A7과 장성 진원면 A8 중 통근·학군 여건에 맞는 블록 선택과 모델하우스 방문을 예약하세요.',
        ),
        'premium': (
            '모델하우스 유니트 관람 및 유상옵션·마감재 상세 확인하기',
            '기본 제공 품목과 선택 옵션 비용, 커뮤니티 계획을 모델하우스 상담 시 한 번에 확인하실 수 있습니다.',
        ),
        'arrangement': (
            '선호하는 동·향 라인과 층별 잔여 세대 문의하기',
            '배치도에서 짚어둔 동·호수 라인이 현재 계약 가능한지 빠른 전화 또는 방문예약으로 확인하세요.',
        ),
        'types': (
            '선택한 평면도(84·117·135형) 실물 유니트 방문예약',
            '도면만으로는 가늠하기 어려운 거실 개방감과 수납 동선을 모델하우스에서 직접 확인해 보세요.',
        ),
        'cost': (
            '공고 분양가 외 실시간 계약 조건 · 잔여 세대 견적 받아보기',
            '1차 계약금 1,000만원 정액 진행 조건과 타입·층별 현재 분양 조건을 담당자에게 바로 확인하세요.',
        ),
        'calculator': (
            '계산한 자금 계획으로 중도금·잔금 대출 및 계약 상담받기',
            '모의계산 결과를 바탕으로 내 현금 흐름에 맞는 잔여 동·호수와 납부 일정을 안내받으실 수 있습니다.',
        ),
        'directions': (
            '마륵동 모델하우스 대기 없는 우선 관람 예약하기',
            '방문 전 연락처를 남겨 두시면 원하시는 시간대에 맞춰 담당자 지정 안내와 사은품 혜택을 챙겨 드립니다.',
        ),
        'pyeong': (
            '비교한 평형(84·117·135㎡) 실물 모델하우스 관람 예약',
            '평수 계산으로 정한 면적의 실제 체감 공간과 잔여 세대 분양가를 모델하우스에서 확인하세요.',
        ),
        'score': (
            '청약 조건 외 현재 가능한 선착순·잔여 세대 상담 신청',
            '가점 확인과 별도로 지금 바로 계약·상담이 가능한 블록과 주택형이 있는지 빠르게 물어보세요.',
        ),
        'loan': (
            '예상 월 상환액에 맞는 주택형 · 층별 분양가 상담받기',
            '계산하신 월 상환 부담에 맞춰 A7 84㎡와 A8 117·135㎡ 중 최적의 세대를 추천받으세요.',
        ),
        'guide': (
            '호반써밋 첨단3지구 1:1 분양 조건 · 모델하우스 방문 상담',
            '가이드에서 확인한 팩트를 기준으로 현재 남아 있는 동·호수와 계약 조건을 담당자에게 바로 문의하세요.',
        ),
    }
    title, desc = copy_map.get(route_key, copy_map['overview'])
    btn_visit = '방문예약 · 빠른 상담'
    btn_tel = '1600-5184 바로 문의'
    gift = '사전 예약 후 현장 방문 상담 완료 시 메가커피 아메리카노 1잔 증정 (1인 1회)'
    return (
        f'<aside class="section-wrap inline-cta-box" aria-label="상담 및 방문예약 안내">'
        f'<div class="inline-cta-copy">'
        f'<span class="inline-cta-kicker">MOHAMOA 1:1 분양 안내</span>'
        f'<h2>{esc(title)}</h2>'
        f'<p>{esc(desc)}</p>'
        f'<p class="inline-cta-gift">{esc(gift)}</p>'
        f'</div>'
        f'<div class="inline-cta-actions">'
        f'<button type="button" class="primary" data-open-booking data-cta-pos="{esc(route_key)}-inline">{esc(btn_visit)} ↗</button>'
        f'<a class="secondary" href="tel:16005184" data-cta-pos="{esc(route_key)}-tel">{esc(btn_tel)} ↗</a>'
        f'</div>'
        f'</aside>'
    )
