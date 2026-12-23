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

  // бегущая строка дугой: 30% окружности, от левого края вверх к центру и вниз направо
  document.querySelectorAll('.marquee[data-arc]').forEach(function (box) {
    var NS = 'http://www.w3.org/2000/svg';
    var SWEEP = 0.30;                       // доля круга, которую занимает дуга
    var half = SWEEP * Math.PI;             // половина угла дуги, рад
    var words = [];
    box.querySelectorAll('.marquee__track span').forEach(function (s) {
      if (words.indexOf(s.textContent) < 0) words.push(s.textContent);
    });
    var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var svg, tp, unit = 0, shift = 0, last = 0, seen = true, w0 = 0, uid = 'arc' + Math.random().toString(36).slice(2, 7);

    function el(name, attrs) {
      var n = document.createElementNS(NS, name);
      for (var k in attrs) n.setAttribute(k, attrs[k]);
      return n;
    }
    function arc(cx, cy, r, a) {             // дуга от угла -a до +a (0 — вверх)
      return 'M' + (cx - r * Math.sin(a)) + ' ' + (cy - r * Math.cos(a)) +
        ' A' + r + ' ' + r + ' 0 0 1 ' + (cx + r * Math.sin(a)) + ' ' + (cy - r * Math.cos(a));
    }
    function build() {
      var W = box.clientWidth;
      if (!W || W === w0) return;
      w0 = W;
      var fs = Math.max(15, Math.min(18, W * 0.013));
      var band = Math.round(fs * 3.1), gap = fs * 1.45;
      var R = W / (2 * Math.sin(half));
      var top = band / 2 + 2;
      var cy = top + R;
      var H = Math.ceil(top + R * (1 - Math.cos(half)) + band / 2 / Math.cos(half) + 2);
      var ext = half + band / R + 0.05;     // концы ленты уходят за края
      if (svg) svg.remove();
      svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, height: H, focusable: 'false' });
      svg.appendChild(el('path', { d: arc(W / 2, cy, R, ext), class: 'arc__edge', 'stroke-width': band + 2 }));
      svg.appendChild(el('path', { d: arc(W / 2, cy, R, ext), class: 'arc__band', 'stroke-width': band }));
      var guide = el('path', { id: uid, d: arc(W / 2, cy, R - fs * 0.36, ext), fill: 'none' });
      svg.appendChild(guide);
      var text = el('text', { class: 'arc__txt', 'font-size': fs });
      tp = el('textPath', { href: '#' + uid });
      tp.setAttributeNS('http://www.w3.org/1999/xlink', 'xlink:href', '#' + uid);
      text.appendChild(tp);
      svg.appendChild(text);
      box.appendChild(svg);
      box.classList.add('is-arc');
      // следующий блок заезжает под дугу: до нижнего края ленты у края контента + отступ 32px
      var next = box.nextElementSibling, wrap = next && next.querySelector('.wrap');
      box.style.marginBottom = ''; box.style.background = '';
      if (wrap) {
        var cs = getComputedStyle(wrap);
        var edge = wrap.getBoundingClientRect().left - box.getBoundingClientRect().left + parseFloat(cs.paddingLeft);
        var dx = Math.min(W / 2 - edge, R * 0.999);
        var low = cy - Math.sqrt(R * R - dx * dx) + band / 2 / Math.cos(Math.asin(dx / R));
        var lift = H - low - 32 + parseFloat(getComputedStyle(next).paddingTop);
        if (lift > 0) {
          box.style.marginBottom = -Math.round(lift) + 'px';
          // чёрный фон только там, где под строкой нет следующего блока
          box.style.background = 'linear-gradient(var(--black), var(--black)) top / 100% ' + Math.round(H - lift) + 'px no-repeat';
        }
      }
      function addSet() {
        words.forEach(function (w) {
          var t = el('tspan', { dx: gap }); t.textContent = w; tp.appendChild(t);
          var d = el('tspan', { dx: gap, class: 'arc__dot' }); d.textContent = '•'; tp.appendChild(d);
        });
      }
      addSet();
      unit = text.getComputedTextLength();
      var need = Math.ceil(guide.getTotalLength() / unit) + 1;
      for (var i = 0; i < need; i++) addSet();
      // старт так, чтобы в центре не было пустоты
      shift = shift % unit;
      tp.setAttribute('startOffset', -shift);
    }
    function tick(t) {
      if (seen && unit && last) {
        shift = (shift + (t - last) * 0.05) % unit;   // 50 px/с
        tp.setAttribute('startOffset', -shift);
      }
      last = t;
      requestAnimationFrame(tick);
    }
    build();
    window.addEventListener('resize', build);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { w0 = 0; build(); });
    if (!still) requestAnimationFrame(tick);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (e) { seen = e[0].isIntersecting; last = 0; }).observe(box);
    }
  });
})();

// «Спрага?»: тёмный блок поднимается куполом (плоский верх, скругленные плечи, косые бока)
// и по мере прокрутки раскрывается на всю ширину. Без JS и при «уменьшении движения» — дуга из CSS.
(function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (!(window.CSS && CSS.supports('clip-path', 'path("M0 0")'))) return;
  var boxes = [].slice.call(document.querySelectorAll('.cta'));
  if (!boxes.length) return;
  var queued = false;

  function lerp(a, b, t) { return a + (b - a) * t; }
  function shape(W, H, p) {
    if (p >= 1) return 'none';
    var x = lerp(W * 0.27, 0, p);                       // где начинается плоский верх
    var s = Math.min(H, lerp(Math.max(W * 0.42, 260), 0, p)); // высота косых боков
    var len = Math.sqrt(x * x + s * s);
    var r = Math.min(lerp(Math.min(W * 0.16, 240), 0, p), len * 0.6, (W - 2 * x) / 2);
    var ux = len ? x / len : 0, uy = len ? s / len : 0;  // единичный вектор вдоль бока к углу
    var ax = x - ux * r, ay = uy * r;                    // точка входа в скругление
    var n = function (v) { return Math.round(v * 10) / 10; };
    return 'path("M0 ' + n(H) + ' L0 ' + n(s) + ' L' + n(ax) + ' ' + n(ay) +
      ' Q' + n(x) + ' 0 ' + n(x + r) + ' 0 L' + n(W - x - r) + ' 0' +
      ' Q' + n(W - x) + ' 0 ' + n(W - ax) + ' ' + n(ay) +
      ' L' + W + ' ' + n(s) + ' L' + W + ' ' + n(H) + ' Z")';
  }
  function update() {
    queued = false;
    var vh = window.innerHeight;
    boxes.forEach(function (b) {
      var r = b.getBoundingClientRect();
      if (r.top > vh + 50 || r.bottom < -50) return;
      var t = Math.max(0, Math.min(1, (vh - r.top) / (vh * 0.9)));
      var p = t * t * (3 - 2 * t);                       // плавный старт и финиш
      b.style.clipPath = shape(b.offsetWidth, b.offsetHeight, p);
    });
  }
  function ask() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', ask, { passive: true });
  window.addEventListener('resize', ask);
  update();
})();
