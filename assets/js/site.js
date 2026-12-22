// beerhop.top — меню, окно заказа, 18+, появление блоков, формы-письма.
(function () {
  var doc = document.documentElement;
  doc.classList.add('js');

  // мобильное меню
  var nav = document.getElementById('nav');
  var burger = document.querySelector('[data-burger]');
  function setMenu(open) {
    nav.classList.toggle('is-open', open);
    doc.classList.toggle('menu-open', open);
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (burger) {
    burger.addEventListener('click', function () { setMenu(!nav.classList.contains('is-open')); });
    document.querySelectorAll('.mnav a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1080) setMenu(false); });
  }

  // окно «Откуда привезти?»
  var sheet = document.getElementById('order');
  document.querySelectorAll('[data-order]').forEach(function (b) {
    b.addEventListener('click', function (e) {
      e.preventDefault();
      setMenu(false);
      if (sheet && sheet.showModal) sheet.showModal();
    });
  });
  if (sheet) {
    sheet.addEventListener('click', function (e) {
      if (e.target === sheet || e.target.closest('[data-close]')) sheet.close();
    });
  }

  // 18+
  var age = document.getElementById('age');
  var ok = false;
  try { ok = localStorage.getItem('bh-age') === '1'; } catch (e) {}
  if (age && !ok) {
    age.hidden = false;
    var yes = age.querySelector('[data-age-yes]');
    yes.focus();
    yes.addEventListener('click', function () {
      try { localStorage.setItem('bh-age', '1'); } catch (e) {}
      age.hidden = true;
      doc.classList.remove('age-pending');
    });
    age.querySelector('[data-age-no]').addEventListener('click', function () {
      age.querySelector('[data-age-denied]').hidden = false;
    });
  }

  // появление при прокрутке
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el, i) {
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.transitionDelay = Math.min(sib, 5) * 70 + 'ms';
      io.observe(el);
    });
  } else {
    items.forEach(function (el) { el.classList.add('is-in'); });
  }

  // «Асортимент»: раскрывается круг под курсором, в фокусе или по нажатию
  document.querySelectorAll('[data-range]').forEach(function (row) {
    var its = Array.prototype.slice.call(row.children);
    its.forEach(function (it) {
      function open() { its.forEach(function (x) { x.classList.toggle('is-on', x === it); }); }
      it.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') open(); });
      it.addEventListener('focus', open);
      it.addEventListener('click', open);
    });
  });

  // вакансия из карточки подставляется в форму
  document.querySelectorAll('[data-job]').forEach(function (a) {
    a.addEventListener('click', function () {
      var sel = document.querySelector('#form select[name="vacancy"]');
      if (sel) sel.value = a.getAttribute('data-job');
    });
  });

  // формы открывают письмо с заполненными полями
  document.querySelectorAll('form[data-mailto]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var lines = [];
      f.querySelectorAll('input, select, textarea').forEach(function (el) {
        var label = el.closest('label').querySelector('span').textContent;
        if (el.value.trim()) lines.push(label + ': ' + el.value.trim());
      });
      window.location.href = 'mailto:' + f.dataset.mailto +
        '?subject=' + encodeURIComponent(f.dataset.subject) +
        '&body=' + encodeURIComponent(lines.join('\n'));
    });
  });
})();
