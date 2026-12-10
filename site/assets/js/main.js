/* Menu, language switch, scroll reveal and active section. */
(function () {
  'use strict';
  var root = document.documentElement;

  // language
  function setLang(l) {
    root.setAttribute('data-lang', l);
    root.setAttribute('lang', l);
    try { localStorage.setItem('lang', l); } catch (e) { /* private mode */ }
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.setLang === l));
    });
  }
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {
    b.addEventListener('click', function () { setLang(b.dataset.setLang); });
  });
  setLang(root.getAttribute('data-lang') || 'es');

  // mobile menu
  var burger = document.getElementById('burger'), menu = document.getElementById('menu');
  function open(v) { menu.classList.toggle('open', v); burger.setAttribute('aria-expanded', String(v)); }
  burger.addEventListener('click', function () { open(!menu.classList.contains('open')); });
  menu.addEventListener('click', function (e) { if (e.target.closest('a')) open(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') open(false); });

  // reveal on scroll (content stays visible without IntersectionObserver)
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else items.forEach(function (el) { el.classList.add('in'); });

  // highlight the section in view
  var links = {};
  menu.querySelectorAll('a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting || !links[en.target.id]) return;
        Object.keys(links).forEach(function (k) { links[k].classList.toggle('active', k === en.target.id); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(links).forEach(function (id) { var s = document.getElementById(id); if (s) spy.observe(s); });
  }

  // chronological timelines: the line grows with the scroll, items light up
  var tls = document.querySelectorAll('.ctl');
  if (tls.length) {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var update = function () {
      var vh = window.innerHeight;
      tls.forEach(function (tl) {
        var r = tl.getBoundingClientRect();
        var p = reduce ? 1 : Math.max(0, Math.min(1, (vh * 0.75 - r.top) / r.height));
        tl.style.setProperty('--p', p.toFixed(3));
        tl.querySelectorAll('.ctl-item').forEach(function (it) {
          if (reduce || it.getBoundingClientRect().top < vh * 0.82) it.classList.add('on');
        });
      });
    };
    var queued = false;
    window.addEventListener('scroll', function () {
      if (!queued) { queued = true; requestAnimationFrame(function () { queued = false; update(); }); }
    }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }
})();
