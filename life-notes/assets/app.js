// 오늘의 실속노트 — 홈 카테고리 필터 (외부 라이브러리 없음)
(function () {
  var buttons = document.querySelectorAll('.filter-btn');
  var cards = document.querySelectorAll('#post-grid .post-card');
  var empty = document.getElementById('empty-state');
  if (!buttons.length) return;

  // 카테고리별 글 수를 카드에서 자동 계산해 표시 (새 글 발행 시 별도 수정 불필요)
  var counts = { '전체': cards.length };
  cards.forEach(function (card) {
    (card.getAttribute('data-cats') || '').split(/\s+/).forEach(function (c) {
      if (!c) return;
      counts[c] = (counts[c] || 0) + 1;
    });
  });
  document.querySelectorAll('[data-count-for]').forEach(function (el) {
    var key = el.getAttribute('data-count-for');
    el.textContent = String(counts[key] || 0);
  });

  function apply(cat) {
    var shown = 0;
    cards.forEach(function (card) {
      var cats = (card.getAttribute('data-cats') || '').split(/\s+/);
      var match = cat === '전체' || cats.indexOf(cat) !== -1;
      card.hidden = !match;
      if (match) shown++;
    });
    buttons.forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-cat') === cat ? 'true' : 'false');
    });
    if (empty) empty.hidden = shown !== 0;
    try {
      if (cat === '전체') {
        history.replaceState(null, '', location.pathname + location.search);
      } else {
        history.replaceState(null, '', '?cat=' + encodeURIComponent(cat));
      }
    } catch (e) { /* file:// 등에서 무시 */ }
  }

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      apply(btn.getAttribute('data-cat'));
    });
  });

  // URL ?cat= 값이 있으면 그 카테고리로 시작
  var qs = new URLSearchParams(location.search);
  var initial = qs.get('cat');
  if (initial && Array.prototype.some.call(buttons, function (b) { return b.getAttribute('data-cat') === initial; })) {
    apply(initial);
  } else {
    apply('전체');
  }
})();
