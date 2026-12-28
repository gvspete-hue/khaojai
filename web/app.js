/* KhaoJai web desk — vanilla JS, no build step. */
(() => {
  'use strict';

  // ------------------------------------------------------------------ i18n
  const I18N = {
    en: {
      brandTag: 'Thai paperwork, read and sorted',
      eyebrow: 'THAI DOCUMENT AGENT · NEMOTRON 3.5 SUPER VL ON NEBIUS TOKEN FACTORY',
      heroTitle: 'Snap a Thai document.<br>Get your next move.',
      heroSub: 'A TM.47 receipt, an MEA bill, a school invoice — upload a photo. KhaoJai reads it with NVIDIA Nemotron 3.5 Super VL on Nebius Token Factory, converts the Buddhist-Era dates with a deterministic Thai calendar engine, cross-checks the reading on the same photo, and checks current rules with Tavily. You get a plain-language action card and calendar reminders.',
      dzTitle: 'Drop a photo, or choose a file',
      dzHint: 'JPEG · PNG · WebP · up to 8 MB',
      chooseBtn: 'Choose photo',
      changeBtn: 'Change',
      noteLabel: 'Add a note (optional)',
      notePlaceholder: 'e.g. My visa expires next week — is this enough?',
      sampleLabel: 'No photo handy? Try a sample:',
      sample90day: '90-day receipt',
      sampleMea: 'Electricity bill',
      sampleSchool: 'School invoice',
      analyzeBtn: 'Read this document',
      analyzeBusy: 'Reading…',
      hintLive: 'Live mode: your photo is sent to Nebius Token Factory for this analysis and is not stored on the server.',
      hintDemo: 'Demo mode: the server has no Nebius key, so the three bundled samples return canned analyses. Add NEBIUS_API_KEY to .env to read your own documents.',
      hintOffline: 'Offline preview: the backend is not reachable from this page, so the sample buttons load precomputed analyses.',
      modeLive: 'Live · Nemotron 3.5 Super VL on Nebius Token Factory',
      modeDemo: 'Demo mode · sample analyses',
      modeOffline: 'Offline preview',
      emptyTitle: 'What you get back',
      empty1t: 'What it is',
      empty1d: 'A plain-language summary and the facts printed on the page.',
      empty2t: 'What to do, by when',
      empty2d: 'Actions with dates converted from the Thai Buddhist Era and checked twice.',
      empty3t: 'Reminders',
      empty3d: 'One click to add the deadlines to your calendar (.ics) and save it to your desk.',
      emptyFoot: 'Nothing you upload is stored on the server. Your desk lives in this browser only.',
      loading: [
        'Sending your photo to Nemotron 3.5 Super VL on Nebius Token Factory…',
        'Converting Thai Buddhist-Era dates with the calendar engine…',
        'Running the verification pass on the same photo…',
        'Checking current rules with Tavily…',
      ],
      loadingDefault: 'Reading your document…',
      errAnalyze: 'Could not read that document: {msg}',
      errType: 'Please choose a JPEG, PNG or WebP image.',
      errSize: 'That image is larger than the upload limit.',
      errNetwork: 'Could not reach the KhaoJai server.',
      risk: { none: 'No action', info: 'For information', action_soon: 'Action soon', urgent: 'Urgent' },
      confidence: 'confidence {p}%',
      nextDeadline: 'Next deadline',
      dueLine: 'Due {date}',
      dueToday: 'due today',
      overdueBy: (n) => `${n} day${n === 1 ? '' : 's'} overdue`,
      inDays: (n) => `in ${n} day${n === 1 ? '' : 's'}`,
      dday: 'due today',
      doNext: 'Do this next',
      where: 'Where',
      bring: 'Bring',
      ifMissed: 'If missed',
      datesTitle: 'Dates on the document',
      thRaw: 'Printed',
      thCe: 'Gregorian',
      thMeaning: 'Meaning',
      meanings: { issue: 'issue date', due: 'due date', valid_until: 'valid until', period_start: 'period start', period_end: 'period end', other: 'other' },
      beConverted: (be) => `พ.ศ. ${be} → C.E.`,
      correctedFrom: (c) => `corrected (was ${c})`,
      unparsed: 'could not parse',
      moneyTitle: 'Amounts',
      total: 'Total',
      verifyTitle: 'Verification pass',
      verifyAgree: 'Second reading agrees with the first',
      verifyDisagree: 'Second reading corrected the first',
      verifyOff: 'Verification did not run',
      verifyConf: 'verifier confidence {p}%',
      corrections: 'Corrections applied',
      correctionApplied: 'applied',
      correctionSkipped: 'not applied (path not found)',
      missingItems: 'Visible on the document but missing from the first pass',
      verifierNotes: 'Verifier notes',
      rulesTitle: 'Rule check',
      ruleChecked: 'Checked live with Tavily · {n} source(s)',
      ruleNoKey: 'No live rule check — general guidance shown (Tavily key not configured)',
      ruleNoType: 'No live rule check for this document type — general guidance shown',
      ruleDisabled: 'Rule check was turned off for this analysis',
      ruleError: 'Live check failed — general guidance shown: {msg}',
      sources: 'Sources',
      generalGuidance: 'General guidance',
      checkTitle: 'Check these by eye',
      pointsTitle: 'Key points',
      transcriptTitle: 'Transcription & extracted fields',
      transcriptLabel: 'Transcription',
      fieldsLabel: 'Fields',
      saveDesk: 'Add to my desk',
      savedDesk: 'Saved to my desk ✓',
      icsBtn: 'Download .ics reminder',
      copyBtn: 'Copy summary',
      copied: 'Copied ✓',
      noDeadlines: 'This document has no dates to remind you about.',
      costLine: (calls, cost) => `${calls} model call${calls === 1 ? '' : 's'} · est. $${cost} USD`,
      costUnknown: (calls) => `${calls} model call${calls === 1 ? '' : 's'}`,
      demoRibbon: 'Demo mode — this is a canned sample analysis, not a live model call.',
      deskTitle: 'My desk',
      deskHint: 'Documents you keep here stay in this browser (localStorage).',
      deskEmpty: 'Nothing saved yet. Analyze a document and press “Add to my desk”.',
      downloadAll: 'Download all reminders (.ics)',
      remove: 'Remove',
      noDue: 'No deadline',
      howTitle: 'How KhaoJai works',
      how1t: 'Vision on Nebius Token Factory',
      how1d: 'The photo goes straight to nvidia/Nemotron-3.5-Super-VL through the Nebius Token Factory API — no third-party router — and comes back as strict JSON: document type, transcription, dates, amounts, actions.',
      how2t: 'Dates checked by code, twice',
      how2d: 'Thai documents are dated in the Buddhist Era (B.E. 2569 = 2026). A deterministic Thai calendar engine converts every printed date and overrules the model when they disagree. Then a verification pass re-reads the same photo and any corrections are applied.',
      how3t: 'Current rules, sourced',
      how3d: "For known document types KhaoJai queries Tavily within the issuing authority's domain (immigration.go.th, mea.or.th, …) and writes short notes citing only the pages it retrieved. Deadlines become .ics calendar reminders.",
      footerNote: 'KhaoJai is a reading aid, not legal advice. Always confirm dates and fees with the issuing office.',
      footerCredit: 'Powered by Nebius Token Factory (nvidia/Nemotron-3.5-Super-VL) · Tavily · an open-source MIT project.',
      failure: 'Something went wrong',
    },
    ko: {
      brandTag: '태국 서류, 읽고 정리해 드립니다',
      eyebrow: '태국 서류 에이전트 · NEBIUS TOKEN FACTORY의 NEMOTRON 3.5 SUPER VL',
      heroTitle: '태국 서류 사진 한 장,<br>다음 할 일까지.',
      heroSub: 'ตม.47 영수증, MEA 전기요금, 학교 학비 고지서 — 사진을 올리면 Nebius Token Factory의 NVIDIA Nemotron 3.5 Super VL이 읽고, 결정론적 태국 달력 엔진이 불기 날짜를 서기로 바꾸며, 같은 사진으로 한 번 더 검증하고, Tavily로 현행 규정을 확인합니다. 쉬운 말의 할 일 카드와 캘린더 알림을 받습니다.',
      dzTitle: '사진을 끌어다 놓거나 파일 선택',
      dzHint: 'JPEG · PNG · WebP · 최대 8MB',
      chooseBtn: '사진 선택',
      changeBtn: '바꾸기',
      noteLabel: '메모 추가 (선택)',
      notePlaceholder: '예: 다음 주에 비자가 만료돼요 — 이걸로 충분한가요?',
      sampleLabel: '사진이 없으면 샘플로:',
      sample90day: '90일 체류신고',
      sampleMea: '전기요금',
      sampleSchool: '학교 학비',
      analyzeBtn: '이 서류 읽기',
      analyzeBusy: '읽는 중…',
      hintLive: '실시간 모드: 사진은 이 분석을 위해 Nebius Token Factory로 전송되며 서버에 저장하지 않습니다.',
      hintDemo: '데모 모드: 서버에 Nebius 키가 없어, 포함된 샘플 3종은 미리 준비된 분석 결과를 돌려줍니다. 내 서류를 읽으려면 .env에 NEBIUS_API_KEY를 넣으세요.',
      hintOffline: '오프라인 미리보기: 이 페이지에서는 백엔드에 닿지 않아 샘플 버튼이 미리 계산된 분석을 불러옵니다.',
      modeLive: '실시간 · Nebius Token Factory의 Nemotron 3.5 Super VL',
      modeDemo: '데모 모드 · 샘플 분석',
      modeOffline: '오프라인 미리보기',
      emptyTitle: '받게 되는 것',
      empty1t: '무엇인지',
      empty1d: '쉬운 말 요약과 서류에 인쇄된 사실.',
      empty2t: '무엇을 언제까지',
      empty2d: '불기 날짜를 서기로 바꾸고 두 번 확인한 할 일과 기한.',
      empty3t: '알림',
      empty3d: '한 번에 캘린더(.ics)에 기한을 넣고 내 책상에 저장.',
      emptyFoot: '올린 사진은 서버에 저장되지 않습니다. 내 책상은 이 브라우저에만 있습니다.',
      loading: [
        '사진을 Nebius Token Factory의 Nemotron 3.5 Super VL로 보내는 중…',
        '태국 달력 엔진으로 불기 날짜를 서기로 바꾸는 중…',
        '같은 사진으로 검증 단계를 실행하는 중…',
        'Tavily로 현행 규정을 확인하는 중…',
      ],
      loadingDefault: '서류를 읽는 중…',
      errAnalyze: '서류를 읽지 못했습니다: {msg}',
      errType: 'JPEG, PNG, WebP 이미지를 선택해 주세요.',
      errSize: '이미지가 업로드 한도를 넘습니다.',
      errNetwork: 'KhaoJai 서버에 닿지 못했습니다.',
      risk: { none: '할 일 없음', info: '참고', action_soon: '곧 기한', urgent: '긴급' },
      confidence: '신뢰도 {p}%',
      nextDeadline: '다음 기한',
      dueLine: '{date}까지',
      dueToday: '오늘 기한',
      overdueBy: (n) => `${n}일 지남`,
      inDays: (n) => `${n}일 남음`,
      dday: '오늘 기한',
      doNext: '다음 할 일',
      where: '어디서',
      bring: '준비물',
      ifMissed: '놓치면',
      datesTitle: '서류의 날짜',
      thRaw: '인쇄된 날짜',
      thCe: '서기',
      thMeaning: '의미',
      meanings: { issue: '발행일', due: '납부·신고 기한', valid_until: '유효기간 만료', period_start: '이용기간 시작', period_end: '이용기간 끝', other: '기타' },
      beConverted: (be) => `불기 ${be} → 서기`,
      correctedFrom: (c) => `정정됨 (원래 ${c})`,
      unparsed: '해석 불가',
      moneyTitle: '금액',
      total: '합계',
      verifyTitle: '검증 단계',
      verifyAgree: '2차 판독이 1차와 일치',
      verifyDisagree: '2차 판독이 1차를 정정',
      verifyOff: '검증 미실행',
      verifyConf: '검증 신뢰도 {p}%',
      corrections: '적용된 정정',
      correctionApplied: '적용',
      correctionSkipped: '미적용 (경로 없음)',
      missingItems: '서류에는 있지만 1차 판독에서 빠진 것',
      verifierNotes: '검증 메모',
      rulesTitle: '규정 확인',
      ruleChecked: 'Tavily 실시간 확인 · 출처 {n}개',
      ruleNoKey: '실시간 규정 확인 없음 — 일반 안내 표시 (Tavily 키 미설정)',
      ruleNoType: '이 서류 유형은 실시간 규정 확인 없음 — 일반 안내 표시',
      ruleDisabled: '이 분석에서는 규정 확인을 껐습니다',
      ruleError: '실시간 확인 실패 — 일반 안내 표시: {msg}',
      sources: '출처',
      generalGuidance: '일반 안내',
      checkTitle: '눈으로 확인하세요',
      pointsTitle: '핵심',
      transcriptTitle: '전사문과 추출 필드',
      transcriptLabel: '전사문',
      fieldsLabel: '필드',
      saveDesk: '내 책상에 저장',
      savedDesk: '저장됨 ✓',
      icsBtn: '.ics 알림 받기',
      copyBtn: '요약 복사',
      copied: '복사됨 ✓',
      noDeadlines: '이 서류에는 알림을 만들 날짜가 없습니다.',
      costLine: (calls, cost) => `모델 호출 ${calls}회 · 추정 $${cost} USD`,
      costUnknown: (calls) => `모델 호출 ${calls}회`,
      demoRibbon: '데모 모드 — 실제 모델 호출이 아닌 미리 준비된 샘플 분석입니다.',
      deskTitle: '내 책상',
      deskHint: '여기 담은 서류는 이 브라우저(localStorage)에만 저장됩니다.',
      deskEmpty: '아직 저장한 서류가 없습니다. 서류를 분석하고 “내 책상에 저장”을 누르세요.',
      downloadAll: '알림 전체 .ics',
      remove: '삭제',
      noDue: '기한 없음',
      howTitle: 'KhaoJai는 이렇게 동작합니다',
      how1t: 'Nebius Token Factory의 비전 모델',
      how1d: '사진은 제3자 라우터 없이 Nebius Token Factory API의 nvidia/Nemotron-3.5-Super-VL로 바로 전달되어, 서류 유형·전사문·날짜·금액·할 일을 엄격한 JSON으로 돌려받습니다.',
      how2t: '날짜는 코드가 두 번 확인',
      how2d: '태국 서류는 불기(พ.ศ.)로 날짜를 씁니다(불기 2569 = 서기 2026). 결정론적 태국 달력 엔진이 인쇄된 모든 날짜를 서기로 바꾸고 모델과 다르면 코드가 이깁니다. 이어서 같은 사진으로 검증 단계가 다시 읽고, 정정을 적용합니다.',
      how3t: '현행 규정을 출처와 함께',
      how3d: '알려진 서류 유형이면 발행 기관 도메인(immigration.go.th, mea.or.th 등) 안에서 Tavily로 검색해, 실제로 가져온 페이지만 인용해 짧은 메모를 씁니다. 기한은 .ics 캘린더 알림이 됩니다.',
      footerNote: 'KhaoJai는 읽기를 돕는 도구이지 법률 자문이 아닙니다. 날짜와 수수료는 발행 기관에 확인하세요.',
      footerCredit: 'Nebius Token Factory(nvidia/Nemotron-3.5-Super-VL) · Tavily · MIT 오픈소스 프로젝트.',
      failure: '문제가 생겼습니다',
    },
  };

  const SAMPLES = {
    '90day': { img: 'sample_90day_receipt.png', demo: '90day' },
    mea: { img: 'sample_mea_bill.png', demo: 'mea' },
    school: { img: 'sample_school_invoice.png', demo: 'school' },
  };

  const DESK_KEY = 'khaojai.desk.v1';
  const CHECKS_KEY = 'khaojai.checks.v1';
  const LANG_KEY = 'khaojai.lang.v1';

  const state = {
    lang: 'en',
    health: null,
    offline: false,
    file: null,
    previewUrl: null,
    busy: false,
    result: null,
    desk: loadJSON(DESK_KEY, []),
    checks: loadJSON(CHECKS_KEY, {}),
    loadingTimer: null,
  };

  function loadJSON(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }
  function saveJSON(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (e) {
      /* storage full or disabled — the app still works without saving */
    }
  }

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function h(tag, props, ...children) {
    const node = document.createElement(tag);
    if (props) {
      for (const [key, value] of Object.entries(props)) {
        if (value === null || value === undefined || value === false) continue;
        if (key === 'class') node.className = value;
        else if (key === 'text') node.textContent = value;
        else if (key === 'html') node.innerHTML = value; // static, trusted strings only
        else if (key === 'dataset') Object.assign(node.dataset, value);
        else if (key.startsWith('on') && typeof value === 'function') node.addEventListener(key.slice(2).toLowerCase(), value);
        else if (key === 'checked' || key === 'disabled' || key === 'selected') node[key] = Boolean(value);
        else node.setAttribute(key, value === true ? '' : value);
      }
    }
    append(node, children);
    return node;
  }
  function append(node, children) {
    for (const child of children.flat(Infinity)) {
      if (child === null || child === undefined || child === false) continue;
      node.appendChild(child instanceof Node ? child : document.createTextNode(String(child)));
    }
  }

  function t(key, ...args) {
    const value = I18N[state.lang][key];
    if (typeof value === 'function') return value(...args);
    if (Array.isArray(value)) return value;
    return value === undefined ? key : value;
  }

  // ------------------------------------------------------------------ date helpers
  function todayBangkokISO() {
    try {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) {
      const d = new Date(Date.now() + 7 * 3600 * 1000);
      return d.toISOString().slice(0, 10);
    }
  }
  function daysLeft(iso) {
    if (!iso) return null;
    const target = Date.parse(iso + 'T00:00:00Z');
    if (Number.isNaN(target)) return null;
    const today = Date.parse(todayBangkokISO() + 'T00:00:00Z');
    return Math.round((target - today) / 86400000);
  }
  function urgencyOf(days) {
    if (days === null || days === undefined) return 'none';
    if (days < 0) return 'overdue';
    if (days === 0) return 'today';
    if (days <= 3) return 'urgent';
    if (days <= 14) return 'action_soon';
    return 'planned';
  }
  function fmtDate(iso) {
    if (!iso) return '';
    const d = new Date(iso + 'T00:00:00');
    if (Number.isNaN(d.getTime())) return iso;
    try {
      return new Intl.DateTimeFormat(state.lang === 'ko' ? 'ko-KR' : 'en-GB', { year: 'numeric', month: 'short', day: 'numeric' }).format(d);
    } catch (e) {
      return iso;
    }
  }
  function daysPhrase(days) {
    if (days === null || days === undefined) return '';
    if (days < 0) return t('overdueBy', -days);
    if (days === 0) return t('dueToday');
    return t('inDays', days);
  }
  function countdownLabel(days) {
    if (days === null || days === undefined) return '';
    if (days > 0) return `D-${days}`;
    if (days === 0) return 'D-DAY';
    return `D+${-days}`;
  }
  function fmtMoney(amount) {
    if (amount === null || amount === undefined) return '';
    try {
      return new Intl.NumberFormat(state.lang === 'ko' ? 'ko-KR' : 'en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(amount);
    } catch (e) {
      return String(amount);
    }
  }

  // ------------------------------------------------------------------ static chrome
  const STATIC_FIELDS = [
    ['#brandTag', 'brandTag'], ['#eyebrow', 'eyebrow'], ['#heroTitle', 'heroTitle', true], ['#heroSub', 'heroSub'],
    ['#dzTitle', 'dzTitle'], ['#dzHint', 'dzHint'], ['#changeBtn', 'changeBtn'], ['#noteLabel', 'noteLabel'],
    ['#sampleLabel', 'sampleLabel'], ['#sample90day', 'sample90day'], ['#sampleMea', 'sampleMea'], ['#sampleSchool', 'sampleSchool'],
    ['#emptyTitle', 'emptyTitle'], ['#empty1t', 'empty1t'], ['#empty1d', 'empty1d'], ['#empty2t', 'empty2t'], ['#empty2d', 'empty2d'],
    ['#empty3t', 'empty3t'], ['#empty3d', 'empty3d'], ['#emptyFoot', 'emptyFoot'],
    ['#deskTitle', 'deskTitle'], ['#deskHint', 'deskHint'], ['#downloadAllBtn', 'downloadAll'],
    ['#howTitle', 'howTitle'], ['#how1t', 'how1t'], ['#how1d', 'how1d'], ['#how2t', 'how2t'], ['#how2d', 'how2d'], ['#how3t', 'how3t'], ['#how3d', 'how3d'],
    ['#footerNote', 'footerNote'], ['#footerCredit', 'footerCredit'],
  ];

  function applyStatic() {
    document.documentElement.lang = state.lang;
    for (const [sel, key, isHtml] of STATIC_FIELDS) {
      const node = $(sel);
      if (!node) continue;
      if (isHtml) node.innerHTML = t(key);
      else node.textContent = t(key);
    }
    $('#noteInput').placeholder = t('notePlaceholder');
    $('#chooseBtn').textContent = t('chooseBtn');
    updateModeBadge();
    updateAnalyzeButton();
    renderDesk();
    if (state.result) renderResult(state.result);
  }

  function updateModeBadge() {
    const badge = $('#modeBadge');
    const hint = $('#demoHint');
    badge.classList.remove('live', 'demo');
    if (state.offline) {
      badge.textContent = t('modeOffline');
      badge.classList.add('demo');
      hint.textContent = t('hintOffline');
    } else if (state.health && state.health.live) {
      badge.textContent = t('modeLive');
      badge.classList.add('live');
      badge.title = `${state.health.models.vision} · ${state.health.models.text}`;
      hint.textContent = t('hintLive');
    } else {
      badge.textContent = t('modeDemo');
      badge.classList.add('demo');
      hint.textContent = t('hintDemo');
    }
  }

  function updateAnalyzeButton() {
    const btn = $('#analyzeBtn');
    btn.disabled = !state.file || state.busy || state.offline;
    btn.textContent = state.busy ? t('analyzeBusy') : t('analyzeBtn');
    $$('.chip.sample').forEach((chip) => { chip.disabled = state.busy; });
  }

  // ------------------------------------------------------------------ upload handling
  function setPreviewFromBlob(blob, name) {
    if (state.previewUrl) URL.revokeObjectURL(state.previewUrl);
    state.previewUrl = URL.createObjectURL(blob);
    const img = $('#previewImg');
    img.src = state.previewUrl;
    img.alt = name || 'Selected document';
    $('#dzEmpty').classList.add('hidden');
    $('#dzPreview').classList.remove('hidden');
    $('#chooseBtn').classList.add('hidden');
  }
  function setPreviewFromUrl(url, name) {
    if (state.previewUrl && state.previewUrl.startsWith('blob:')) URL.revokeObjectURL(state.previewUrl);
    state.previewUrl = null;
    const img = $('#previewImg');
    img.src = url;
    img.alt = name || 'Selected document';
    $('#dzEmpty').classList.add('hidden');
    $('#dzPreview').classList.remove('hidden');
    $('#chooseBtn').classList.add('hidden');
  }

  function acceptFile(file) {
    if (!file) return;
    const okType = ['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || /\.(jpe?g|png|webp)$/i.test(file.name || '');
    if (!okType) { showError(t('errType')); return; }
    const limit = (state.health && state.health.max_upload_bytes) || 8 * 1024 * 1024;
    if (file.size > limit) { showError(t('errSize')); return; }
    hideError();
    state.file = file;
    setPreviewFromBlob(file, file.name);
    updateAnalyzeButton();
  }

  // ------------------------------------------------------------------ analyze
  async function analyzeCurrent() {
    if (!state.file || state.busy || state.offline) return;
    state.busy = true;
    updateAnalyzeButton();
    hideError();
    $('#emptyState').classList.add('hidden');
    $('#resultCard').classList.add('hidden');
    $('#loadingState').classList.remove('hidden');
    startLoadingStages();

    try {
      const fd = new FormData();
      fd.append('file', state.file, state.file.name || 'document.png');
      fd.append('language', state.lang);
      const note = $('#noteInput').value.trim();
      if (note) fd.append('note', note);
      const resp = await fetch('/api/analyze', { method: 'POST', body: fd });
      if (!resp.ok) {
        let detail = `${resp.status} ${resp.statusText}`;
        try {
          const payload = await resp.json();
          if (payload && payload.detail) detail = typeof payload.detail === 'string' ? payload.detail : JSON.stringify(payload.detail);
        } catch (e) { /* not JSON */ }
        throw new Error(detail);
      }
      const result = await resp.json();
      stopLoadingStages();
      $('#loadingState').classList.add('hidden');
      setResult(result);
    } catch (err) {
      stopLoadingStages();
      $('#loadingState').classList.add('hidden');
      $('#emptyState').classList.remove('hidden');
      const message = err && err.message && err.message !== 'Failed to fetch' ? err.message : t('errNetwork');
      showError(t('errAnalyze').replace('{msg}', message));
    } finally {
      state.busy = false;
      updateAnalyzeButton();
    }
  }

  function startLoadingStages() {
    const steps = t('loading');
    const list = $('#loadingSteps');
    const text = $('#loadingText');
    list.innerHTML = '';
    text.textContent = t('loadingDefault');
    steps.forEach((s, i) => {
      list.appendChild(h('li', { text: s, dataset: { idx: String(i) } }));
    });
    let index = 0;
    const tick = () => {
      Array.from(list.children).forEach((li, i) => {
        li.className = i < index ? 'done' : (i === index ? 'active' : '');
      });
      text.textContent = steps[Math.min(index, steps.length - 1)] || t('loadingDefault');
      index = (index + 1) % (steps.length + 1);
    };
    tick();
    stopLoadingStages();
    state.loadingTimer = setInterval(tick, 2600);
  }
  function stopLoadingStages() {
    if (state.loadingTimer) { clearInterval(state.loadingTimer); state.loadingTimer = null; }
  }

  function showError(message) {
    const box = $('#errorBox');
    box.textContent = message;
    box.classList.remove('hidden');
  }
  function hideError() { $('#errorBox').classList.add('hidden'); }

  // ------------------------------------------------------------------ sample loading
  async function loadSample(key) {
    if (state.busy) return;
    const sample = SAMPLES[key];
    if (!sample) return;
    hideError();
    const imgUrl = `../samples/${sample.img}`;
    try {
      if (state.offline) {
        // Offline preview (e.g. GitHub Pages): show the precomputed demo JSON.
        const resp = await fetch(`demo/${sample.demo}_${state.lang}.json`);
        if (!resp.ok) throw new Error(`demo ${resp.status}`);
        const result = await resp.json();
        setPreviewFromUrl(imgUrl, sample.img);
        setResult(result);
        return;
      }
      const imgResp = await fetch(imgUrl);
      if (!imgResp.ok) throw new Error(`sample ${imgResp.status}`);
      const blob = await imgResp.blob();
      const file = new File([blob], sample.img, { type: blob.type || 'image/png' });
      state.file = file;
      setPreviewFromBlob(blob, sample.img);
      updateAnalyzeButton();
      await analyzeCurrent();
    } catch (err) {
      showError(t('errAnalyze').replace('{msg}', (err && err.message) || String(err)));
    }
  }

  // ------------------------------------------------------------------ result rendering
  function setResult(result) {
    state.result = result;
    hideError();
    $('#emptyState').classList.add('hidden');
    $('#loadingState').classList.add('hidden');
    renderResult(result);
    const card = $('#resultCard');
    card.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function renderResult(result) {
    const card = $('#resultCard');
    card.innerHTML = '';
    card.classList.remove('hidden');
    const isSaved = state.desk.some((d) => d.id === result.id);

    if (result.provider === 'mock' && !state.offline) {
      card.appendChild(h('div', { class: 'demo-ribbon', text: t('demoRibbon') }));
    }
    if (result.provider === 'mock' && state.offline) {
      card.appendChild(h('div', { class: 'demo-ribbon', text: t('demoRibbon') }));
    }

    // --- header card
    const head = h('div', { class: 'rc-card' });
    const top = h('div', { class: 'rc-top' });
    const leftBadges = h('div', {},
      h('span', { class: 'doc-badge', text: result.doc_type_label }),
      h('span', { class: 'rc-confidence', text: t('confidence').replace('{p}', Math.round((result.confidence || 0) * 100)) }),
    );
    top.appendChild(leftBadges);
    const riskClass = ['urgent', 'action_soon', 'info', 'none'].includes(result.risk_level) ? result.risk_level : 'info';
    top.appendChild(h('span', { class: `risk ${riskClass}`, text: (t('risk')[result.risk_level] || result.risk_level) }));
    head.appendChild(top);
    if (result.issuer) head.appendChild(h('div', { class: 'rc-issuer', text: result.issuer }));
    if (result.title_th) head.appendChild(h('div', { class: 'rc-title-th', text: result.title_th }));
    if (result.summary) head.appendChild(h('p', { class: 'rc-summary', text: result.summary }));

    if (result.next_due) {
      const days = daysLeft(result.next_due);
      const urg = urgencyOf(days);
      const boxClass = (urg === 'overdue' || urg === 'today' || urg === 'urgent') ? 'urgent' : (urg === 'action_soon' ? 'action_soon' : '');
      const box = h('div', { class: `deadline-box ${boxClass}`, style: 'margin-top:16px;' },
        h('div', { class: 'deadline-count', text: countdownLabel(days) }),
        h('div', {},
          h('div', { class: 'deadline-main', text: `${t('nextDeadline')} · ${fmtDate(result.next_due)}` }),
          h('div', { class: 'deadline-sub', text: result.risk_reason || daysPhrase(days) }),
        ),
      );
      head.appendChild(box);
    } else if (result.risk_reason) {
      head.appendChild(h('div', { class: 'rc-issuer', text: result.risk_reason }));
    }
    card.appendChild(head);

    // --- actions
    if (Array.isArray(result.actions) && result.actions.length) {
      const section = h('section', { class: 'rc-section' },
        h('h3', {}, `${t('doNext')} `, h('span', { class: 'count', text: `(${result.actions.length})` })),
      );
      const list = h('ul', { class: 'actions' });
      result.actions.forEach((action, i) => {
        const checkKey = `${result.id}|${i}`;
        const checked = Boolean(state.checks[checkKey]);
        const li = h('li', { class: `action${checked ? ' done' : ''}` });
        const headRow = h('div', { class: 'act-head' });
        const checkbox = h('input', {
          type: 'checkbox',
          'aria-label': action.action,
          checked,
        });
        checkbox.addEventListener('change', () => {
          if (checkbox.checked) state.checks[checkKey] = true;
          else delete state.checks[checkKey];
          saveJSON(CHECKS_KEY, state.checks);
          li.classList.toggle('done', checkbox.checked);
        });
        headRow.appendChild(checkbox);
        headRow.appendChild(h('span', { class: 'act-title', text: action.action }));
        if (action.due_date) {
          const days = daysLeft(action.due_date);
          const urg = urgencyOf(days);
          headRow.appendChild(h('span', { class: `due-chip ${urg}`, text: `${fmtDate(action.due_date)} · ${daysPhrase(days)}` }));
        }
        li.appendChild(headRow);
        if (action.where) li.appendChild(h('div', { class: 'act-meta' }, h('b', { text: `${t('where')}: ` }), action.where));
        if (Array.isArray(action.bring) && action.bring.length) {
          li.appendChild(h('div', { class: 'act-meta' },
            h('b', { text: `${t('bring')}: ` }),
            h('span', { class: 'bring-chips' }, action.bring.map((item) => h('span', { class: 'bring-chip', text: item }))),
          ));
        }
        if (action.if_missed) li.appendChild(h('div', { class: 'act-meta act-missed' }, h('b', { text: `${t('ifMissed')}: ` }), action.if_missed));
        list.appendChild(li);
      });
      section.appendChild(list);
      card.appendChild(section);
    }

    // --- dates + money
    const hasDates = Array.isArray(result.dates) && result.dates.length;
    const hasMoney = Array.isArray(result.money) && result.money.length;
    if (hasDates || hasMoney) {
      const cols = h('div', { class: `rc-cols${hasDates && hasMoney ? '' : ' single'}` });
      if (hasDates) {
        const rows = result.dates.map((d) => {
          const meaning = (t('meanings')[d.meaning] || d.meaning || '');
          const notes = [];
          if (d.corrected && d.original_ce_claim) notes.push(h('span', { class: 'conv-note corrected', text: t('correctedFrom', d.original_ce_claim) }));
          else if (d.is_be && d.be_year) notes.push(h('span', { class: 'conv-note', text: t('beConverted', d.be_year) }));
          if (!d.ce) notes.push(h('span', { class: 'conv-note corrected', text: t('unparsed') }));
          return h('tr', { title: d.note || '' },
            h('td', { class: 'raw' }, d.raw),
            h('td', {}, h('span', { class: 'ce', text: d.ce ? fmtDate(d.ce) : '—' }), notes),
            h('td', {}, h('span', { class: 'mean-pill', text: meaning })),
          );
        });
        cols.appendChild(h('section', { class: 'rc-section' },
          h('h3', { text: t('datesTitle') }),
          h('table', { class: 'dates-table' },
            h('thead', {}, h('tr', {}, h('th', { text: t('thRaw') }), h('th', { text: t('thCe') }), h('th', { text: t('thMeaning') }))),
            h('tbody', {}, rows),
          ),
        ));
      }
      if (hasMoney) {
        const maxAmount = Math.max(...result.money.map((m) => (typeof m.amount_thb === 'number' ? m.amount_thb : 0)), 0);
        const items = result.money.map((m) => {
          const isTotal = /total|합계|รวม/i.test(m.label || '') || (maxAmount > 0 && m.amount_thb === maxAmount && result.money.length > 1);
          return h('li', { class: isTotal ? 'total' : '' },
            h('span', { class: 'money-label' }, m.label, m.raw && m.raw !== m.label ? h('small', { text: m.raw }) : null),
            h('span', { class: 'money-amount', text: m.amount_thb !== null && m.amount_thb !== undefined ? `${fmtMoney(m.amount_thb)} THB` : (m.raw || '') }),
          );
        });
        cols.appendChild(h('section', { class: 'rc-section' },
          h('h3', { text: t('moneyTitle') }),
          h('ul', { class: 'money-list' }, items),
        ));
      }
      card.appendChild(cols);
    }

    // --- verification
    const v = result.verification || {};
    const verifySection = h('section', { class: 'rc-section' }, h('h3', { text: t('verifyTitle') }));
    const vline = h('div', { class: 'verify-line' });
    if (v.ran) {
      if (v.agree === false) vline.appendChild(h('span', { class: 'pill warn', text: t('verifyDisagree') }));
      else vline.appendChild(h('span', { class: 'pill ok', text: t('verifyAgree') }));
      if (typeof v.confidence === 'number') vline.appendChild(h('span', { text: t('verifyConf').replace('{p}', Math.round(v.confidence * 100)) }));
      if (v.model) vline.appendChild(h('span', { class: 'cost', text: v.model }));
    } else {
      vline.appendChild(h('span', { class: 'pill off', text: t('verifyOff') }));
    }
    verifySection.appendChild(vline);

    const appliedCorrections = (v.corrections || []).filter((c) => c && c.applied);
    if (appliedCorrections.length) {
      verifySection.appendChild(h('div', { class: 'hint', text: t('corrections') }));
      verifySection.appendChild(h('ul', { class: 'correction-list' }, appliedCorrections.map((c) => h('li', {},
        h('code', { text: c.path }),
        ' ',
        h('span', { class: 'crossed', text: stringifyValue(c.extracted) }),
        ' → ',
        h('span', { class: 'fixed', text: stringifyValue(c.correct) }),
        c.reason ? h('span', { class: 'cost', text: ` — ${c.reason}` }) : null,
      ))));
    } else if ((v.corrections || []).length) {
      verifySection.appendChild(h('ul', { class: 'correction-list' }, v.corrections.map((c) => h('li', {},
        h('code', { text: c.path || '' }), ' ', h('span', { class: 'apply-status', text: t('correctionSkipped') }),
      ))));
    }
    if (Array.isArray(v.missing) && v.missing.length) {
      verifySection.appendChild(h('div', { class: 'hint', text: t('missingItems') }));
      verifySection.appendChild(h('ul', { class: 'note-list' }, v.missing.map((m) => h('li', { text: m }))));
    }
    if (Array.isArray(v.notes) && v.notes.length) {
      verifySection.appendChild(h('div', { class: 'hint', text: t('verifierNotes') }));
      verifySection.appendChild(h('ul', { class: 'note-list' }, v.notes.map((n) => h('li', { text: n }))));
    }
    card.appendChild(verifySection);

    // --- rule check
    const rc = result.rule_check || {};
    const ruleSection = h('section', { class: 'rc-section' }, h('h3', { text: t('rulesTitle') }));
    let ruleStatus = '';
    if (rc.status === 'checked') ruleStatus = t('ruleChecked').replace('{n}', String((rc.sources || []).length));
    else if (rc.status === 'skipped_no_key') ruleStatus = t('ruleNoKey');
    else if (rc.status === 'skipped_no_type') ruleStatus = t('ruleNoType');
    else if (rc.status === 'skipped_disabled') ruleStatus = t('ruleDisabled');
    else if (rc.status === 'error') ruleStatus = t('ruleError').replace('{msg}', rc.error || '');
    else ruleStatus = rc.status || '';
    ruleSection.appendChild(h('p', { class: 'rule-status', text: ruleStatus }));

    if (Array.isArray(rc.notes) && rc.notes.length) {
      ruleSection.appendChild(h('ul', { class: 'rule-list' }, rc.notes.map((n) => h('li', {},
        n.note,
        n.source_url ? h('span', { class: 'rule-src' }, h('a', { href: n.source_url, target: '_blank', rel: 'noopener noreferrer', text: n.source_title || n.source_url })) : null,
      ))));
    }
    if (Array.isArray(rc.static_notes) && rc.static_notes.length) {
      ruleSection.appendChild(h('div', { class: 'hint', text: t('generalGuidance') }));
      ruleSection.appendChild(h('ul', { class: 'static-notes' }, rc.static_notes.map((n) => h('li', { text: n }))));
    }
    if (Array.isArray(rc.sources) && rc.sources.length) {
      ruleSection.appendChild(h('div', { class: 'hint', text: t('sources') }));
      ruleSection.appendChild(h('ul', { class: 'rule-list' }, rc.sources.map((s) => h('li', {},
        h('a', { href: s.url, target: '_blank', rel: 'noopener noreferrer', text: s.title || s.url }),
        s.snippet ? h('span', { class: 'rule-src', text: s.snippet.slice(0, 180) + (s.snippet.length > 180 ? '…' : '') }) : null,
      ))));
    }
    card.appendChild(ruleSection);

    // --- uncertainty
    if (Array.isArray(result.uncertainty) && result.uncertainty.length) {
      const u = h('section', { class: 'rc-section' }, h('h3', { text: t('checkTitle') }));
      u.appendChild(h('ul', { class: 'uncertainty-list' }, result.uncertainty.map((item) => h('li', { class: item.severity === 'info' ? 'info' : '', text: item.issue }))));
      card.appendChild(u);
    }

    // --- key points
    if (Array.isArray(result.key_points) && result.key_points.length) {
      card.appendChild(h('section', { class: 'rc-section' },
        h('h3', { text: t('pointsTitle') }),
        h('ul', { class: 'points-list' }, result.key_points.map((p) => h('li', { text: p }))),
      ));
    }

    // --- transcript & fields
    if (result.transcription || (result.fields && Object.keys(result.fields).length)) {
      const details = h('details', { class: 'transcript' }, h('summary', { text: t('transcriptTitle') }));
      const grid = h('div', { class: 'transcript-grid' });
      grid.appendChild(h('div', {}, h('div', { class: 'hint', text: t('transcriptLabel') }), h('pre', { text: result.transcription || '—' })));
      const fieldRows = Object.entries(result.fields || {})
        .filter(([, value]) => value !== null && value !== undefined && value !== '')
        .map(([key, value]) => h('tr', {}, h('td', { text: key }), h('td', { text: typeof value === 'object' ? JSON.stringify(value) : String(value) })));
      grid.appendChild(h('div', {}, h('div', { class: 'hint', text: t('fieldsLabel') }), h('table', { class: 'fields-table' }, fieldRows)));
      details.appendChild(grid);
      card.appendChild(details);
    }

    // --- footer actions
    const footer = h('div', { class: 'rc-footer' });
    const savedNow = state.desk.some((d) => d.id === result.id);
    const saveBtn = h('button', { type: 'button', class: 'btn primary small', text: savedNow ? t('savedDesk') : t('saveDesk') });
    saveBtn.addEventListener('click', () => {
      addToDesk(result);
      renderResult(result);
    });
    const icsBtn = h('button', { type: 'button', class: 'btn ghost small', text: t('icsBtn') });
    icsBtn.addEventListener('click', () => downloadIcs(result));
    const copyBtn = h('button', { type: 'button', class: 'btn ghost small', text: t('copyBtn') });
    copyBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(summaryText(result));
        copyBtn.textContent = t('copied');
        setTimeout(() => { copyBtn.textContent = t('copyBtn'); }, 1800);
      } catch (e) { /* clipboard may be blocked */ }
    });
    footer.appendChild(saveBtn);
    footer.appendChild(icsBtn);
    footer.appendChild(copyBtn);
    footer.appendChild(h('span', { class: 'spacer' }));
    const usage = result.usage || {};
    if (usage.calls) {
      footer.appendChild(h('span', {
        class: 'cost',
        text: (usage.estimated_cost_usd !== null && usage.estimated_cost_usd !== undefined)
          ? t('costLine', usage.calls, Number(usage.estimated_cost_usd).toFixed(4))
          : t('costUnknown', usage.calls),
      }));
    }
    card.appendChild(footer);
    void isSaved;
  }

  function stringifyValue(value) {
    if (value === null || value === undefined) return '∅';
    if (typeof value === 'object') return JSON.stringify(value);
    return String(value);
  }

  function summaryText(result) {
    const lines = [];
    lines.push(`[KhaoJai] ${result.doc_type_label}`);
    if (result.next_due) lines.push(`${t('nextDeadline')}: ${fmtDate(result.next_due)} (${daysPhrase(daysLeft(result.next_due))})`);
    lines.push('');
    lines.push(result.summary || '');
    if (Array.isArray(result.actions) && result.actions.length) {
      lines.push('');
      lines.push(`${t('doNext')}:`);
      result.actions.forEach((a, i) => {
        lines.push(`${i + 1}. ${a.action}${a.due_date ? ` — ${fmtDate(a.due_date)}` : ''}`);
        if (a.where) lines.push(`   ${t('where')}: ${a.where}`);
        if (Array.isArray(a.bring) && a.bring.length) lines.push(`   ${t('bring')}: ${a.bring.join(', ')}`);
      });
    }
    return lines.join('\n');
  }

  // ------------------------------------------------------------------ .ics
  async function downloadIcs(result) {
    const events = [];
    (result.actions || []).forEach((a, i) => {
      if (a.due_date) {
        events.push({ date: a.due_date, summary: a.action, description: (result.summary || '').slice(0, 240), uid: `${result.id}-a${i}` });
      }
    });
    if (result.next_due && !events.some((e) => e.date === result.next_due)) {
      events.push({ date: result.next_due, summary: `${result.doc_type_label} — ${t('nextDeadline')}`, description: (result.summary || '').slice(0, 240), uid: `${result.id}-due` });
    }
    if (!events.length) { showError(t('noDeadlines')); return; }
    await deliverIcs(events, `khaojai-${result.doc_type}-${result.next_due || 'reminder'}.ics`);
  }

  async function deliverIcs(events, filename) {
    if (!state.offline) {
      try {
        const resp = await fetch('/api/ics', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ events, calendar_name: 'KhaoJai reminders' }),
        });
        if (resp.ok) {
          triggerDownload(await resp.blob(), filename);
          return;
        }
      } catch (e) { /* fall through to client-side builder */ }
    }
    triggerDownload(new Blob([buildIcsClient(events)], { type: 'text/calendar;charset=utf-8' }), filename);
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = h('a', { href: url, download: filename, style: 'display:none' });
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 3000);
  }

  function escIcs(text) {
    return String(text || '').replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
  }
  function buildIcsClient(events) {
    const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//KhaoJai//Thai Paperwork Desk//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:KhaoJai reminders'];
    for (const e of events) {
      const start = e.date.replace(/-/g, '');
      const next = new Date(Date.parse(e.date + 'T00:00:00Z') + 86400000).toISOString().slice(0, 10).replace(/-/g, '');
      lines.push('BEGIN:VEVENT', `UID:${e.uid || Math.random().toString(16).slice(2)}@khaojai`, `DTSTAMP:${stamp}`,
        `DTSTART;VALUE=DATE:${start}`, `DTEND;VALUE=DATE:${next}`, `SUMMARY:${escIcs(e.summary)}`);
      if (e.description) lines.push(`DESCRIPTION:${escIcs(e.description)}`);
      lines.push('BEGIN:VALARM', 'TRIGGER:-P2D', 'ACTION:DISPLAY', `DESCRIPTION:${escIcs(e.summary)}`, 'END:VALARM', 'END:VEVENT');
    }
    lines.push('END:VCALENDAR');
    return lines.join('\r\n') + '\r\n';
  }

  // ------------------------------------------------------------------ desk (localStorage)
  function addToDesk(result) {
    const existing = state.desk.findIndex((d) => d.id === result.id);
    if (existing >= 0) state.desk.splice(existing, 1);
    state.desk.unshift(result);
    if (state.desk.length > 40) state.desk.length = 40;
    saveJSON(DESK_KEY, state.desk);
    renderDesk();
  }

  function renderDesk() {
    const list = $('#deskList');
    if (!list) return;
    list.innerHTML = '';
    const btn = $('#downloadAllBtn');
    if (btn) btn.disabled = state.desk.length === 0;
    if (!state.desk.length) {
      list.appendChild(h('div', { class: 'desk-empty', text: t('deskEmpty') }));
      return;
    }
    const sorted = [...state.desk].sort((a, b) => {
      const da = a.next_due ? Date.parse(a.next_due) : Infinity;
      const db = b.next_due ? Date.parse(b.next_due) : Infinity;
      return da - db;
    });
    for (const item of sorted) {
      const days = item.next_due ? daysLeft(item.next_due) : null;
      const urg = urgencyOf(days);
      const row = h('div', { class: 'desk-item', role: 'button', tabindex: '0' });
      row.appendChild(h('div', { class: 'd-main' },
        h('div', { class: 'd-title', text: item.doc_type_label || item.doc_type }),
        h('div', { class: 'd-sub', text: (item.summary || '').slice(0, 110) + ((item.summary || '').length > 110 ? '…' : '') }),
      ));
      row.appendChild(h('div', { class: `d-when ${urg}`, text: item.next_due ? `${fmtDate(item.next_due)} · ${daysPhrase(days)}` : t('noDue') }));
      const removeBtn = h('button', { type: 'button', class: 'd-remove', title: t('remove'), 'aria-label': t('remove'), text: '✕' });
      removeBtn.addEventListener('click', (ev) => {
        ev.stopPropagation();
        state.desk = state.desk.filter((d) => d.id !== item.id);
        saveJSON(DESK_KEY, state.desk);
        renderDesk();
      });
      row.appendChild(removeBtn);
      row.addEventListener('click', () => setResult(item));
      row.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); setResult(item); } });
      list.appendChild(row);
    }
  }

  async function downloadAll() {
    if (!state.desk.length) return;
    const events = [];
    for (const item of state.desk) {
      (item.actions || []).forEach((a, i) => {
        if (a.due_date) events.push({ date: a.due_date, summary: a.action, description: (item.summary || '').slice(0, 240), uid: `${item.id}-a${i}` });
      });
      if (item.next_due && !(item.actions || []).some((a) => a.due_date === item.next_due)) {
        events.push({ date: item.next_due, summary: `${item.doc_type_label} — ${t('nextDeadline')}`, description: (item.summary || '').slice(0, 240), uid: `${item.id}-due` });
      }
    }
    // de-duplicate by UID
    const seen = new Set();
    const unique = events.filter((e) => (seen.has(e.uid) ? false : (seen.add(e.uid), true)));
    if (!unique.length) { showError(t('noDeadlines')); return; }
    await deliverIcs(unique, 'khaojai-all-reminders.ics');
  }

  // ------------------------------------------------------------------ events
  function wire() {
    const dropzone = $('#dropzone');
    const fileInput = $('#fileInput');

    const openPicker = () => { if (!state.busy) fileInput.click(); };
    $('#chooseBtn').addEventListener('click', (ev) => { ev.stopPropagation(); openPicker(); });
    $('#changeBtn').addEventListener('click', (ev) => { ev.stopPropagation(); openPicker(); });
    dropzone.addEventListener('click', (ev) => {
      if (ev.target.closest('button')) return;
      openPicker();
    });
    dropzone.addEventListener('keydown', (ev) => {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); openPicker(); }
    });
    fileInput.addEventListener('change', () => {
      if (fileInput.files && fileInput.files[0]) acceptFile(fileInput.files[0]);
      fileInput.value = '';
    });
    ['dragenter', 'dragover'].forEach((name) => dropzone.addEventListener(name, (ev) => { ev.preventDefault(); dropzone.classList.add('dragover'); }));
    ['dragleave', 'drop'].forEach((name) => dropzone.addEventListener(name, (ev) => { ev.preventDefault(); dropzone.classList.remove('dragover'); }));
    dropzone.addEventListener('drop', (ev) => {
      const file = ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files[0];
      if (file) acceptFile(file);
    });

    $('#noteInput').addEventListener('keydown', (ev) => {
      if ((ev.metaKey || ev.ctrlKey) && ev.key === 'Enter') { ev.preventDefault(); analyzeCurrent(); }
    });
    $('#analyzeBtn').addEventListener('click', analyzeCurrent);

    $$('.chip.sample').forEach((chip) => {
      chip.addEventListener('click', () => loadSample(chip.dataset.sample));
    });

    $$('.lang-switch button').forEach((btn) => {
      btn.addEventListener('click', () => {
        const lang = btn.dataset.lang;
        if (lang === state.lang) return;
        state.lang = lang;
        saveJSON(LANG_KEY, lang);
        $$('.lang-switch button').forEach((b) => b.classList.toggle('active', b.dataset.lang === lang));
        applyStatic();
      });
    });

    $('#downloadAllBtn').addEventListener('click', downloadAll);
  }

  async function checkHealth() {
    try {
      const resp = await fetch('/api/health', { headers: { Accept: 'application/json' } });
      const contentType = resp.headers.get('content-type') || '';
      if (!resp.ok || !contentType.includes('application/json')) throw new Error('not the API');
      state.health = await resp.json();
      state.offline = false;
    } catch (e) {
      state.offline = true;
      state.health = null;
    }
  }

  async function init() {
    const savedLang = loadJSON(LANG_KEY, null);
    if (savedLang === 'en' || savedLang === 'ko') state.lang = savedLang;
    else if ((navigator.language || '').toLowerCase().startsWith('ko')) state.lang = 'ko';
    $$('.lang-switch button').forEach((b) => b.classList.toggle('active', b.dataset.lang === state.lang));
    wire();
    applyStatic();
    await checkHealth();
    applyStatic();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
