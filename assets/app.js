// Навігація звіту: вкладки розділів (угорі) + меню розділу (ліворуч).
// Стан зберігається в адресі сторінки: #s3-2 = розділ 3, третя панель.
(function () {
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  var sections = Array.prototype.slice.call(document.querySelectorAll('.sec'));
  var lastPane = {}; // остання відкрита панель кожного розділу

  function show(secId, paneId, push) {
    var sec = document.getElementById(secId) || sections[0];
    secId = sec.id;
    var panes = Array.prototype.slice.call(sec.querySelectorAll('.pane'));
    var pane = (paneId && document.getElementById(paneId)) ||
               (lastPane[secId] && document.getElementById(lastPane[secId])) || panes[0];
    if (pane.parentNode.parentNode.parentNode !== sec) { pane = panes[0]; }

    sections.forEach(function (s) { s.hidden = s !== sec; });
    tabs.forEach(function (t) {
      var on = t.dataset.sec === secId;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    panes.forEach(function (p) { p.hidden = p !== pane; });
    Array.prototype.forEach.call(sec.querySelectorAll('.side'), function (b) {
      b.classList.toggle('active', b.dataset.pane === pane.id);
    });
    lastPane[secId] = pane.id;
    if (push) { history.replaceState(null, '', '#' + pane.id); }
  }

  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      show(t.dataset.sec, null, true);
      window.scrollTo({ top: Math.min(window.scrollY, document.querySelector('.tabs').offsetTop) });
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll('.side'), function (b) {
    b.addEventListener('click', function () {
      show(b.dataset.pane.split('-')[0], b.dataset.pane, true);
      var panes = b.closest('.layout').querySelector('.panes');
      if (panes.getBoundingClientRect().top < 0) { panes.scrollIntoView(); }
    });
  });

  function fromHash() {
    var h = location.hash.replace('#', '');
    if (/^s\d+-\d+$/.test(h)) { show(h.split('-')[0], h, false); }
    else if (/^s\d+$/.test(h)) { show(h, null, false); }
    else { show('s1', null, false); }
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
  // після початкового завантаження з #адресою не «стрибаємо» вниз до панелі
  if (location.hash) { setTimeout(function () { window.scrollTo(0, 0); }, 0); }

  // Висота панелі вкладок потрібна, щоб «липке» бічне меню не ховалося під нею
  function measureTabs() {
    document.documentElement.style.setProperty('--tabs-h', document.querySelector('.tabs').offsetHeight + 'px');
  }
  window.addEventListener('resize', measureTabs);
  measureTabs();

  // Знімки, які додаються вручну: якщо файлу ще немає — показуємо підписану рамку
  Array.prototype.forEach.call(document.querySelectorAll('img[data-placeholder]'), function (img) {
    function swap() {
      var box = document.createElement('div');
      box.className = 'placeholder';
      box.innerHTML = '<strong></strong><span></span>';
      box.firstChild.textContent = img.dataset.placeholder;
      box.lastChild.textContent = 'файл: ' + img.dataset.file;
      img.replaceWith(box);
    }
    if (img.complete && img.naturalWidth === 0) { swap(); }
    else { img.addEventListener('error', swap); }
  });
})();
