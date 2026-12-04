(() => {
  const byId = id => document.getElementById(id);
  const data = window.HOBAN_DATA;
  const modal = document.querySelector('.reservation-modal');
  const form = document.querySelector('.reservation-form');
  const hideToday = byId('popup-hide-today');
  const preferenceKey = modal.dataset.popupPreferenceKey;
  let hiddenToday = false;
  try { hiddenToday = window.PopupPreference.isSuppressed(localStorage.getItem(preferenceKey), Date.now()); }
  catch (_) { /* Storage can be unavailable; booking must continue to work. */ }
  hideToday.checked = hiddenToday;
  // 팝업은 처음 열 때 자동으로 띄우지 않고 하단 바·방문예약 버튼을 눌렀을 때만 연다.
  function saveDisplayPreference() {
    try {
      if (hideToday.checked) localStorage.setItem(preferenceKey, String(window.PopupPreference.nextKstMidnight(Date.now())));
      else localStorage.removeItem(preferenceKey);
    } catch (_) { /* A browser storage restriction must not block closing. */ }
  }

  // 유입 경로·UTM·CTA 전환 추적 초기화
  const attrKey = 'hoban:attribution';
  function initAttribution() {
    try {
      if (sessionStorage.getItem(attrKey)) return;
      const qs = new URLSearchParams(location.search);
      const utm = {};
      for (const k of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content']) {
        const v = qs.get(k);
        if (v) utm[k] = v.slice(0, 80);
      }
      sessionStorage.setItem(attrKey, JSON.stringify({
        landingPath: location.pathname.slice(0, 120),
        referrer: (document.referrer || '').slice(0, 160),
        utm
      }));
    } catch (_) { /* 저장소 제한 시 무시 */ }
  }
  initAttribution();
  window.__MOHAMOA_GET_ATTRIBUTION = () => {
    let baseAttr = {};
    try { baseAttr = JSON.parse(sessionStorage.getItem(attrKey) || '{}'); } catch (_) {}
    return {
      ...baseAttr,
      currentPath: location.pathname.slice(0, 120),
      ctaPosition: window.__MOHAMOA_LAST_CTA || '',
      consultMode: window.__MOHAMOA_CONSULT_MODE || 'booking'
    };
  };
  window.__MOHAMOA_TRACK = (eventName, detail = {}) => {
    const payload = { event: eventName, sourceVariant: window.RESERVATION_CONFIG?.sourceVariant || '', path: location.pathname, ...detail };
    try { if (Array.isArray(window.dataLayer)) window.dataLayer.push(payload); } catch (_) {}
    try { window.dispatchEvent(new CustomEvent('mohamoa:conversion', { detail: payload })); } catch (_) {}
  };

  const switchers = [...document.querySelectorAll('[data-modal-mode]')];
  const phoneHint = document.querySelector('.modal-phone-only');
  const submitBtn = form?.querySelector('.reservation-submit');
  const visitInput = form?.elements?.visitDateTime;
  const visitLabel = visitInput?.closest('label');
  const blockSelect = document.querySelector('[data-modal-block]');
  const planAssetBase = byId('plan-image') ? new URL('.', byId('plan-image').src) : null;
  const syncModalScroll = () => document.body.classList.toggle('reservation-open', modal.classList.contains('is-open'));
  new MutationObserver(syncModalScroll).observe(modal, { attributes: true, attributeFilter: ['class'] });
  syncModalScroll();
  let returnFocus = null;
  function defaultKstTomorrowMorning() {
    const kstNow = new Date(Date.now() + 9 * 3600000);
    kstNow.setUTCDate(kstNow.getUTCDate() + 1);
    return kstNow.toISOString().slice(0, 10) + 'T10:00';
  }
  function showMode(mode) {
    window.__MOHAMOA_CONSULT_MODE = mode;
    form.hidden = mode === 'phone';
    phoneHint.hidden = mode !== 'phone';
    switchers.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.modalMode === mode)));
    if (visitLabel && visitInput) {
      if (mode === 'quick') {
        visitLabel.hidden = true;
        if (!visitInput.value || (visitInput.min && visitInput.value < visitInput.min)) {
          visitInput.value = defaultKstTomorrowMorning();
        }
        visitInput.setCustomValidity('');
        if (submitBtn) submitBtn.textContent = '빠른 상담 신청';
      } else {
        visitLabel.hidden = false;
        if (submitBtn) submitBtn.textContent = '상담예약 신청';
      }
    }
  }
  switchers.forEach(button => button.addEventListener('click', () => showMode(button.dataset.modalMode)));
  if (blockSelect && form?.elements?.interest) {
    blockSelect.addEventListener('change', () => {
      const blk = blockSelect.value;
      const cur = form.elements.interest.value;
      if (blk === 'A7' && !['84A', '84B'].includes(cur)) form.elements.interest.value = '84A';
      else if (blk === 'A8' && !['117A', '117B', '135'].includes(cur)) form.elements.interest.value = '117A';
    });
  }
  document.querySelectorAll('[data-open-booking]').forEach(button => button.addEventListener('click', () => {
    returnFocus = button;
    window.__MOHAMOA_LAST_CTA = button.dataset.ctaPos || 'page-button';
    const initialMode = button.dataset.ctaPos === 'bottom-consult' ? 'quick' : 'booking';
    modal.classList.add('is-open');
    showMode(initialMode);
    const chosenUnit = byId('plan-unit')?.value || byId('budget-unit')?.value || byId('mohamoa-calculator')?.dataset.currentUnit || '';
    form.elements.interest.value = chosenUnit;
    if (blockSelect && chosenUnit) {
      blockSelect.value = chosenUnit.startsWith('84') ? 'A7' : 'A8';
    }
    window.__MOHAMOA_TRACK('modal_open', { ctaPosition: window.__MOHAMOA_LAST_CTA, mode: initialMode, interest: chosenUnit });
    form.elements.name.focus();
  }));
  document.querySelectorAll('a[href^="tel:"]').forEach(link => {
    link.addEventListener('click', () => {
      window.__MOHAMOA_TRACK('tel_click', { href: link.getAttribute('href'), ctaPosition: link.dataset.ctaPos || 'tel-link' });
    });
  });
  function close() { saveDisplayPreference(); modal.classList.remove('is-open'); if (returnFocus) returnFocus.focus(); }
  document.querySelector('.modal-close').addEventListener('click', close);
  document.querySelector('[data-close-popup]').addEventListener('click', close);
  modal.addEventListener('click', event => { if (event.target === modal) close(); });
  document.addEventListener('keydown', event => {
    if (!modal.classList.contains('is-open')) return;
    if (event.key === 'Escape') close();
    if (event.key === 'Tab') {
      const targets = [...modal.querySelectorAll('a,button,input,select,summary')].filter(el => !el.disabled && el.getClientRects().length > 0);
      const first = targets[0], last = targets[targets.length-1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });
  if (modal.classList.contains('is-open')) document.querySelector('.modal-close').focus();
  const tabs = [...document.querySelectorAll('[data-cost-tab]')];
  function showTab(button) {
    tabs.forEach(tab => {
      const active = tab === button; tab.setAttribute('aria-selected', String(active)); tab.tabIndex = active ? 0 : -1;
      byId(tab.getAttribute('aria-controls')).hidden = !active;
    });
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => showTab(tab));
    tab.addEventListener('keydown', event => {
      const next = event.key === 'ArrowRight' ? (index+1)%tabs.length : event.key === 'ArrowLeft' ? (index+tabs.length-1)%tabs.length : event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length-1 : null;
      if (next !== null) { event.preventDefault(); showTab(tabs[next]); tabs[next].focus(); }
    });
  });
  const won = value => new Intl.NumberFormat('ko-KR').format(value) + '원';
  const selectedUnit = () => data.units.find(unit => unit.id === byId('budget-unit').value);
  function moneyInput(id) {
    const input = byId(id);
    if (!input.validity.valid) throw new Error('현금·대출·추가 비용은 0 이상의 금액으로 입력해주세요.');
    const value = input.value === '' ? 0 : Number(input.value);
    const result = Math.round(value * 10000);
    if (!Number.isFinite(value) || !Number.isSafeInteger(result) || result < 0 || result > 1000000000000) throw new Error('금액 범위를 확인해주세요.');
    return result;
  }
  function updateBudget() {
    if (!byId('budget-unit')) return;
    const unit = selectedUnit(); const row = unit.prices[Number(byId('budget-floor').value)];
    byId('budget-price').value = new Intl.NumberFormat('ko-KR').format(row.won/10000);
    byId('price-context').replaceChildren(document.createTextNode(`${unit.block} · ${unit.id} · ${row.floor} · 2026.06.05 공고의 공급금액입니다. `));
    const source = document.createElement('a'); source.href = `${unit.source_url}#page=${unit.pdf_page}`; source.target = '_blank'; source.rel = 'noopener'; source.textContent = `공고 ${unit.pdf_page}쪽 ↗`; byId('price-context').append(source);
    try {
      const result = window.ModelHouseBudget.calculate(row.won, moneyInput('budget-cash'), moneyInput('budget-loan'), moneyInput('budget-options') + moneyInput('budget-fees'));
      for (const key of ['total','equity','gap','first','second','interim','balance']) byId(`result-${key}`).textContent = won(result[key]);
      byId('budget-error').textContent = '';
    } catch (error) {
      byId('budget-error').textContent = error.message;
      for (const key of ['total','equity','gap','first','second','interim','balance']) byId(`result-${key}`).textContent = '입력한 금액을 확인해 주세요.';
    }
  }
  function updatePlan(id) {
    if (!planAssetBase) return;
    const unit = data.units.find(item => item.id === id);
    const stem = `unit-${id.toLowerCase()}`;
    const imgEl = byId('plan-image');
    imgEl.src = new URL(`${stem}-1200.webp`, planAssetBase).href;
    imgEl.srcset = `${new URL(`${stem}-960.webp`, planAssetBase).href} 960w, ${new URL(`${stem}-1200.webp`, planAssetBase).href} 1200w`;
    imgEl.alt = `공식 ${unit.block} ${id} 확장 기본형 평면도 미리보기`;
    byId('plan-original').href = new URL(`${stem}.jpg`, planAssetBase).href;
    byId('plan-caption').textContent = `${unit.block} · ${id} 확장형 평면도입니다. 이미지를 누르면 면적표와 비확장형 평면도도 볼 수 있습니다. 옵션과 가구, 시공 범위는 계약할 때 확인해 주세요.`;
  }
  byId('plan-unit')?.addEventListener('change', () => {
    if(byId('budget-unit')) byId('budget-unit').value = byId('plan-unit').value; updatePlan(byId('plan-unit').value); updateBudget();
  });
  byId('budget-unit')?.addEventListener('change', () => {
    if(byId('plan-unit')) byId('plan-unit').value = byId('budget-unit').value; updatePlan(byId('budget-unit').value); updateBudget();
  });
  byId('budget-floor')?.addEventListener('change', updateBudget);
  ['budget-cash','budget-loan','budget-options','budget-fees'].forEach(id => byId(id)?.addEventListener('input', updateBudget));
  updateBudget();

  // 하단 방문 상담 바: 날짜는 한국 시간 기준 월·일만 표시하고, 닫으면 이 탭에서 다시 띄우지 않는다.
  const bar = document.querySelector('.visit-bottom-bar');
  if (bar) {
    const dismissedKey = 'hoban:visit-bar-dismissed';
    let dismissed = false;
    try { dismissed = sessionStorage.getItem(dismissedKey) === '1'; } catch (_) { /* 저장소를 못 쓰면 매번 보여 준다 */ }
    if (dismissed) bar.hidden = true; else document.body.classList.add('has-visit-bar');
    const parts = new Intl.DateTimeFormat('ko-KR', { timeZone: 'Asia/Seoul', month: 'numeric', day: 'numeric' }).formatToParts(new Date());
    const get = type => parts.find(part => part.type === type)?.value;
    const label = bar.querySelector('[data-visit-date]');
    if (get('month') && get('day')) label.textContent = `호반써밋 첨단3지구 ${get('month')}월 ${get('day')}일`;
    bar.querySelector('.visit-bottom-close').addEventListener('click', () => {
      bar.hidden = true; document.body.classList.remove('has-visit-bar');
      try { sessionStorage.setItem(dismissedKey, '1'); } catch (_) { /* 이 페이지에서만 닫힌다 */ }
    });
  }

  // 계산기 드롭다운
  document.querySelectorAll('.nav-dropdown').forEach(group => {
    const trigger = group.querySelector('.nav-dropdown-trigger');
    const setOpen = open => { group.classList.toggle('open', open); trigger.setAttribute('aria-expanded', String(open)); };
    trigger.addEventListener('click', () => setOpen(!group.classList.contains('open')));
    group.addEventListener('mouseenter', () => setOpen(true));
    group.addEventListener('mouseleave', () => setOpen(false));
    document.addEventListener('mousedown', event => { if (!group.contains(event.target)) setOpen(false); });
    document.addEventListener('keydown', event => { if (event.key === 'Escape') setOpen(false); });
  });
})();
