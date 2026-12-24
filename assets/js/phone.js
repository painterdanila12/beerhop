// «Чотири кроки» в айфоні: сценарій на екрані. Розмітка — src/phone.py, стилі — assets/css/phone.css.
(function () {
  var root = document.querySelector('[data-phs]');
  if (!root) return;
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var HOLD = 5200; // скільки банка лишається, перш ніж усе почнеться знову

  function Phone(el) {
    var $ = function (s) { return el.querySelector(s); }, $$ = function (s) { return Array.prototype.slice.call(el.querySelectorAll(s)); };
    var screen = $('.ph__s'), finger = $('.finger'), url = $('[data-url]'), street = $('[data-street]');
    var step = 0, count = 0;

    function flag(n) { return function () { el.classList.add('f-' + n); }; }
    function total() { $$('[data-n]').forEach(function (n) { n.textContent = count; }); }
    function clear() {
      el.className = 'ph';
      count = 0; total();
      $$('.plus').forEach(function (p) { p.className = 'plus'; });
      $$('.f b').forEach(function (b) { b.textContent = ''; });
      street.classList.remove('on'); finger.className = 'finger';
    }
    function scene(n) {
      step = n;
      for (var i = 1; i < 5; i++) el.classList.toggle('is-' + i, i === n);
      $$('.sc').forEach(function (s) { var k = +s.dataset.sc; s.classList.toggle('is-now', k === n); s.classList.toggle('is-past', k < n); });
      url.textContent = n === 1 ? 'beerhop.top' : 'parkove.beerhop.top';
    }
    function point(sel) {
      return function () {
        var t = $(sel), x = t.offsetWidth / 2, y = t.offsetHeight / 2;
        for (var n = t; n && n !== screen; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; }
        finger.style.setProperty('--x', x + 'px'); finger.style.setProperty('--y0', y + 'px');
        finger.classList.add('on');
      };
    }
    function press() { finger.classList.add('tap'); }
    function lift() { finger.classList.remove('tap'); }
    function hide() { finger.classList.remove('on', 'tap'); }
    function add(i) {
      return function () {
        var g = $('[data-good="' + i + '"]'), p = g.querySelector('.plus'), s = p.querySelector('s');
        s.textContent = p.classList.contains('has') ? +s.textContent + 1 : 1;
        p.classList.add('has', 'pop'); count++; total(); el.classList.add('f-cart');
      };
    }
    function calmDown() { $$('.pop').forEach(function (p) { p.classList.remove('pop'); }); lift(); }

    // сценарії: [пауза перед дією, дія]
    var S = {
      1: [[500, flag('sheet')], [1000, point('[data-row]')], [750, press], [160, flag('row')], [120, lift], [350, hide], [1250, null]],
      2: [[950, point('[data-good="0"] .plus')], [700, press], [90, add(0)], [200, calmDown], [330, press], [90, add(0)], [200, calmDown],
        [300, point('[data-good="1"] .plus')], [640, press], [90, add(1)], [200, calmDown],
        [300, point('[data-good="3"] .plus')], [640, press], [90, add(3)], [200, calmDown],
        [550, point('[data-cart]')], [750, press], [200, lift], [150, hide], [100, null]],
      3: [[800, point('[data-street]')], [600, press], [120, function () { street.classList.add('on'); el.classList.add('f-kb'); }], [150, lift], [150, hide], [350, null]],
      4: [[150, flag('pour')], [2300, flag('ride')], [2300, flag('can')], [1600, null]]
    };
    el.dataset.addr.split('').forEach(function (ch, i) {
      S[3].push([i % 4 === 3 ? 130 : 85, function () {
        street.querySelector('b').textContent += ch;
        $$('.hit').forEach(function (k) { k.classList.remove('hit'); });
        var k = $$('.kb [data-k]').filter(function (k) { return k.dataset.k === ch.toLowerCase(); })[0];
        if (k) k.classList.add('hit');
      }]);
    });
    S[3].push([150, function () { $$('.hit').forEach(function (k) { k.classList.remove('hit'); }); }], [250, point('[data-done]')], [550, press],
      [150, function () { el.classList.remove('f-kb'); street.classList.remove('on'); }], [120, lift], [80, hide]);
    $$('[data-small]').forEach(function (f, i) { S[3].push([i ? 170 : 300, function () { f.querySelector('b').textContent = f.dataset.small; }]); });
    S[3].push([350, flag('time')], [750, point('[data-pay]')], [700, press], [120, flag('pay')], [200, lift], [250, hide], [250, null]);

    var beats = {};
    Object.keys(S).forEach(function (n) { var t = 0; beats[n] = S[n].map(function (b) { t += b[0]; return { t: t, f: b[1] }; }); });

    return {
      el: el,
      len: function (n) { return beats[n][beats[n].length - 1].t; },
      // fresh — стрибок на крок без анімації переходу
      enter: function (n, fresh) {
        if (fresh) { el.classList.add('no-anim'); clear(); el.classList.add('no-anim'); }
        scene(n);
        if (n >= 3 && !count) { count = 4; total(); }
        if (fresh) { void el.offsetWidth; el.classList.remove('no-anim'); }
        this.i = 0;
      },
      run: function (n, t) { var b = beats[n]; while (this.i < b.length && b[this.i].t <= t) { if (b[this.i].f) b[this.i].f(); this.i++; } },
      // кінцевий кадр кроку, без руху
      still: function (n) { this.enter(n, true); el.classList.add('no-anim'); this.run(n, 1e9); void el.offsetWidth; el.classList.remove('no-anim'); }
    };
  }

  var phone = Phone(root.querySelector('[data-phone]'));
  var items = Array.prototype.slice.call(root.querySelectorAll('[data-step]')), segs = root.querySelectorAll('[data-seg]');
  var btn = root.querySelector('[data-pause]'), cur = 0, t = 0, last = 0, seen = false, paused = false;

  function mark(p) {
    items.forEach(function (li, i) {
      var n = i + 1, v = n < cur ? 1 : n === cur ? p : 0;
      li.classList.toggle('is-on', n === cur);
      li.style.setProperty('--p', v); segs[i].style.setProperty('--p', v);
    });
  }
  function go(n, fresh) { cur = n; t = 0; phone.enter(n, fresh); mark(0); }
  function still(n) { cur = n; phone.still(n); mark(1); }
  function setPaused(v) {
    paused = v;
    btn.classList.toggle('is-paused', v); btn.setAttribute('aria-label', v ? btn.dataset.tPlay : btn.dataset.tPause);
  }
  btn.addEventListener('click', function () { setPaused(!paused); });
  root.addEventListener('click', function (e) {
    var b = e.target.closest('[data-go]'); if (!b) return;
    if (calm) still(+b.dataset.go); else { setPaused(false); go(+b.dataset.go, true); }
  });

  function tick(now) {
    var dt = Math.min(250, now - last); last = now;
    if (!paused) {
      t += dt;
      var len = phone.len(cur) + (cur === 4 ? HOLD : 0);
      phone.run(cur, t); mark(Math.min(1, t / len));
      if (t >= len) { if (cur === 4) go(1, true); else go(cur + 1); }
    }
    if (seen) requestAnimationFrame(tick);
  }
  function wake(v) { if (v === seen) return; seen = v; if (v) { last = performance.now(); requestAnimationFrame(tick); } }

  if (calm) { btn.hidden = true; still(4); return; }
  go(1, true);
  // рухається лише тоді, коли блок на екрані
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { wake(es[es.length - 1].isIntersecting); }, { rootMargin: '-25% 0px -25% 0px' }).observe(root);
  else wake(true);
})();
