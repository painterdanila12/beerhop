/* «Чому наша доставка»: ретро-телевізор. Блок зайшов на екран — камера за 2,3 с облітає телевізор
   збоку до центру (70 кадрів, assets/img/tv/000…069.webp), він вмикається й показує слайди.
   Слайди малюються на 2D-canvas, WebGL робить із них зображення кінескопа.
   Без JS чи WebGL лишається звичайний текст, який віддав сервер (why_section у build.py). */
(function () {
  'use strict';
  var root = document.querySelector('[data-tv]');
  if (!root) return;
  var CFG = JSON.parse(root.querySelector('[data-tv-data]').textContent), SLIDES = CFG.slides, UI = CFG.ui;
  var url = function (name) { return CFG.src.replace('*', name); };
  var BOX = [35.924, 36.511, 28.152, 38.584];   // екран у кадрі, %: ліворуч, зверху, ширина, висота
  var GLASS = [.0917, .1188], BOW = .022;       // форма скла: радіуси кутів, опуклість сторін
  var TRANS = 420, HOLD = 8200, TYPE = 26;      // мс: зміна слайда, показ, одна літера
  var RUN = 2300, BACK = 1100, N = 70;          // мс: обліт уперед, повернення; кадрів
  var GLOW = .3;
  var F = { t: '"Press Start 2P"', sx: .8, lh: 1.34, k: .076, d: 'Handjet', dw: 500, dk: .061, dmin: 18.5, dlh: 1.08, ls: '.045em' };
  var CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ICON = { pause: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1h4v14H3zM9 1h4v14H9z"/></svg>', play: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1l11 7-11 7z"/></svg>' };

  var VS = 'attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}';
  var FS = [
    'precision highp float;varying vec2 v;uniform sampler2D A,B;uniform vec2 R,C;uniform float T,P,W,D,O;',
    'float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}',
    'float n1(float x){float i=floor(x);return mix(h(vec2(i,7.)),h(vec2(i+1.,7.)),smoothstep(0.,1.,fract(x)));}',
    'vec2 ta(vec2 u){return texture2D(A,vec2(u.x,1.-u.y)).ra;}vec2 tb(vec2 u){return texture2D(B,vec2(u.x,1.-u.y)).ra;}',
    'float band(float y,float a,float b,float s){return smoothstep(a-s,a+s,y)*(1.-smoothstep(b-s,b+s,y));}',
    'void main(){',
    // форма скла: скруглений прямокутник з опуклими сторонами
    ' vec2 p=v*2.-1.;vec2 q=p*(1.+W)/(1.+W*(1.-p.yx*p.yx));vec2 hs=vec2(R.x/R.y,1.);vec2 rr=vec2(C.x*hs.x*2.);',
    ' vec2 e=abs(q)*hs-hs*1.0+rr;float sd=length(max(e,0.))+min(max(e.x,e.y),0.)-rr.x;float mask=1.-smoothstep(-.022,-.002,sd);',
    // опуклість зображення
    ' vec2 c=p*(1.+.035*dot(p.yx*p.yx,vec2(1.)))*.985;vec2 u=c*.5+.5;float px=R.y/D;',
    ' float line=.5+.5*cos(v.y*px*6.2832/3.);float g=h(floor(v*R/D/1.35)+floor(T*24.)*vec2(17.3,9.1));',
    ' float vig=pow(clamp((1.-p.x*p.x*.62)*(1.-p.y*p.y*.62),0.,1.),.85);vec3 o;',
    ' float mid=1.-abs(P*2.-1.);',
    // телетекст
    ' float sq=1.+pow(mid,3.)*14.;vec2 w=vec2(u.x,(u.y-.5)*sq+.5);w.x+=(n1(u.y*14.+T*3.)-.5)*.0022;float in1=step(0.,w.y)*step(w.y,1.);',
    ' float s=step(.5,P);vec2 a=mix(ta(w),tb(w),s)*in1;float bl=0.;',
    ' for(int i=0;i<12;i++){float t=float(i)*.5236*1.7;vec2 f=vec2(cos(t),sin(t))*(.006+.0021*float(i));bl+=mix(ta(w+f),tb(w+f),s).y;}bl*=in1/12.;',
    ' float hot=step(.5,1.-a.x/max(a.y,.02))*step(.05,a.y);vec3 tx=mix(vec3(1.,.93,.74),vec3(1.,.79,.05),hot);',
    ' float roll=fract(-T*.09)*1.7-.35;vec3 bg=vec3(.085,.055,.018)*(1.+.55*band(u.y,roll,roll+.22,.09))+(g-.5)*.035;',
    ' o=bg+vec3(1.,.58,.06)*bl*.42;o=mix(o,tx,a.y);o+=vec3(1.,.8,.3)*mid*mid*band(u.y,.485,.515,.01)*.9;o*=mix(mix(.70,1.06,line),1.05,a.y*.75)*(.5+.5*vig);',
    // ввімкнення: точка → лінія → розкриття; O = 1 — звичайна робота
    ' if(O<.999){float lx=smoothstep(0.,.30,O),ly=pow(smoothstep(.34,.72,O),2.2);float hh=max(.010+.012*(1.-lx),ly*1.15);',
    '  float sx=1.-smoothstep(lx*1.12-.05,lx*1.12+.01,abs(p.x));float sy=1.-smoothstep(hh*.55,hh,abs(p.y));',
    '  float halo=exp(-abs(p.y)*9.)*sx*(1.-smoothstep(.34,.7,O));vec3 fl=vec3(1.,.90,.66);',
    '  o=mix(fl*(1.05-.55*ly)+(g-.5)*.35*ly,o,smoothstep(.66,1.,O))*sx*sy+fl*halo*.45;o*=smoothstep(0.,.05,O);}',
    ' o*=.975+.025*n1(T*11.);gl_FragColor=vec4(clamp(o,0.,1.)*mask,1.);}'
  ].join('\n');

  // ---------- WebGL; не вийшло — лишаємо текст із сервера ----------
  var cv = document.createElement('canvas'), gl = cv.getContext('webgl', { antialias: false, alpha: false });
  if (!gl) return;
  var pr = gl.createProgram();
  [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]].forEach(function (x) {
    var s = gl.createShader(x[0]); gl.shaderSource(s, x[1]); gl.compileShader(s); gl.attachShader(pr, s);
  });
  gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var at = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  var U = {}; 'A B R C T P W D O'.split(' ').forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
  var pages = [0, 1].map(function (i) {
    var t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); });
    return { unit: i, c: document.createElement('canvas') };
  });
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);

  // ---------- розмітка ----------
  var img = function (n) { return '<img loading="lazy" decoding="async" src="' + url(n) + '" alt="" width="2400" height="1350">'; };
  var sticky = document.createElement('div'); sticky.className = 'tvb__sticky';
  sticky.innerHTML = '<div class="tvb__stage"><div class="tvb__room">' + img('base.jpg') +
    '<canvas class="tvb__trip" width="1600" height="900"></canvas><div class="tvb__light">' + img('glow.jpg') + '</div>' +
    '<button type="button" class="tvb__scr" style="left:' + BOX[0] + '%;top:' + BOX[1] + '%;width:' + BOX[2] + '%;height:' + BOX[3] + '%"></button></div>' +
    '<button type="button" class="tvb__pause">' + ICON.pause + '</button></div>' +
    '<ul class="tvb__list">' + SLIDES.slice(2).map(function (s, i) { return '<li><button type="button" data-i="' + (i + 2) + '">' + s.t + '</button></li>'; }).join('') + '</ul>';
  root.appendChild(sticky);
  var $ = function (s) { return root.querySelector(s); };
  var stage = $('.tvb__stage'), room = $('.tvb__room'), base = room.firstChild, light = $('.tvb__light'), tc = $('.tvb__trip'), tx = tc.getContext('2d'), scr = $('.tvb__scr'), pause = $('.tvb__pause');
  var list = [].slice.call(root.querySelectorAll('.tvb__list button'));
  scr.appendChild(cv); scr.setAttribute('aria-label', UI.next); pause.setAttribute('aria-label', UI.pause);
  root.classList.add('is-live');

  var W = 0, H = 0, dpr = 1, cur = 0, prev = 0, front = 0, t0 = 0, now = 0, last = 0, paused = false, seen = false, moved = false, shown = -1;
  var on = false, power = 0;

  // тире й короткі слова не лишаються самі на краю рядка
  function tie(t) { return t.replace(/ ([—–])/g, '\u00a0$1').replace(/(^|[ \u00a0])([^\s—–]) /g, '$1$2\u00a0'); }
  function wrap(x, text, max) {
    var out = [], l = '';
    text.split(' ').forEach(function (w) {
      var t = l ? l + ' ' + w : w;
      if (l && x.measureText(t).width > max) { out.push(l); l = w; } else l = t;
    });
    out.push(l); return out;
  }
  // Червоний канал: 1 — світлий текст, 0 — жовтий; альфа — покриття. chars — скільки літер надруковано (null — усі)
  function draw(page, i, chars) {
    var c = page.c, x = c.getContext('2d'), s = SLIDES[i], w = W / dpr, h = H / dpr;
    c.width = W; c.height = H; x.setTransform(dpr, 0, 0, dpr, 0, 0); x.textBaseline = 'alphabetic'; x.textAlign = 'left';
    var max = w * .80, title = tie(s.t.toUpperCase()), text = tie(s.d || '');
    var ts = w * F.k * (s.d ? 1 : 1.28), ds = Math.max(F.dmin, w * F.dk), tl, dl, th, dh, gap;
    var tfont = function () { x.letterSpacing = '0px'; x.font = '400 ' + ts + 'px ' + F.t + ', "Arial Black", sans-serif'; };
    var dfont = function () { x.font = F.dw + ' ' + ds + 'px ' + F.d + ', sans-serif'; x.letterSpacing = F.ls; };
    for (var n = 0; n < 30; n++) {
      tfont(); tl = wrap(x, title, max / F.sx);
      var wide = Math.max.apply(0, tl.map(function (l) { return x.measureText(l).width * F.sx; }));
      dfont(); dl = s.d ? wrap(x, text, max) : [];
      th = tl.length * ts * F.lh; dh = dl.length * ds * F.dlh; gap = s.d ? ds * .75 : 0;
      if (wide > max) ts *= .95; else if (th + gap + dh > h * .74) { ts *= .95; if (n % 2) ds *= .97; } else break;
    }
    var y = (h - th - gap - dh) / 2 + (s.d ? h * .015 : 0), left = w * .10, cnt = chars == null ? 1e9 : chars, cx = 0, cy = 0;
    var put = function (l, yy, sx, color) {
      if (cnt <= 0) return;
      var part = l.slice(0, cnt); cnt -= l.length;
      x.save(); x.translate(left, yy); x.scale(sx, 1); x.fillStyle = color; x.fillText(part, 0, 0); x.restore();
      cx = left + x.measureText(part).width * sx; cy = yy;
    };
    tfont(); tl.forEach(function (l, k) { put(l, y + ts * (F.lh * k + 1.12), F.sx, s.hot || s.d ? '#000' : '#f00'); });
    dfont(); dl.forEach(function (l, k) { put(l, y + th + gap + ds * (F.dlh * k + .86), 1, '#f00'); });
    if (chars != null && Math.floor(now / 380) % 2 === 0) { x.fillStyle = '#000'; x.fillRect(cx + 3, cy - ds * .72, ds * .42, ds * .8); }
    gl.activeTexture(gl.TEXTURE0 + page.unit); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
  }
  var len = function (i) { return (SLIDES[i].t + (SLIDES[i].d || '')).length; };
  var hold = function (i) { return SLIDES[i].s || HOLD; };

  function go(i) {
    prev = cur; cur = (i + SLIDES.length) % SLIDES.length; front = 1 - front; t0 = now; moved = true; shown = -1;
    draw(pages[front], cur, CALM ? null : 0); draw(pages[1 - front], prev, null);
    mark();
  }
  function mark() {
    list.forEach(function (k) { var is = +k.dataset.i === cur; k.setAttribute('aria-current', is); if (!is) k.style.setProperty('--p', 0); });
  }
  function redraw() { if (!W) return; draw(pages[front], cur, null); draw(pages[1 - front], prev, null); shown = -1; frame(); }
  function layout() {
    // кадр ніколи не ріжеться по висоті: вивіска завжди ціла, зайва ширина йде в темряву; на телефоні обрізаються лише темні боки
    var h = stage.clientHeight, w = root.clientWidth;
    root.style.setProperty('--rw', Math.round(Math.min(h * 16 / 9, w < 600 ? w * 2.55 : w * 1.12)) + 'px');
  }
  function size() {
    dpr = Math.max(1.5, Math.min(devicePixelRatio || 1, 2));
    var w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
    if (w && h && (w !== W || h !== H)) { W = cv.width = w; H = cv.height = h; gl.viewport(0, 0, W, H); redraw(); }
  }

  // ---------- обліт камери ----------
  var pics = [], pos = -1, drawn = '', asked = false, tm = 0, going = false, waited = 0;
  function load() {
    if (asked) return; asked = true;
    // спершу рідкі кадри, потім проміжні: обліт можна почати, не чекаючи всіх
    var order = [0, N - 1]; [16, 8, 4, 2, 1].forEach(function (st) { for (var i = 0; i < N; i += st) if (order.indexOf(i) < 0) order.push(i); });
    var next = function () {
      if (!order.length) return;
      var i = order.shift(), m = new Image();
      m.onload = function () { (m.decode ? m.decode() : Promise.resolve()).catch(function () {}).then(function () { pics[i] = m; drawn = ''; if (!seen) paint(); next(); }); };
      m.onerror = next; m.src = url(('00' + i).slice(-3) + '.webp');
    };
    for (var k = 0; k < 6; k++) next();
  }
  function near(i, d) { while (i >= 0 && i < N && !pics[i]) i += d; return i >= 0 && i < N ? i : -1; }
  function paint() {
    var x = Math.max(0, pos) * (N - 1), a = near(Math.floor(x), -1), b = near(Math.ceil(x), 1); if (a < 0) a = b; if (b < 0) b = a; if (a < 0) return;
    var m = b > a ? (x - a) / (b - a) : 0; if (b - a > 1) m = Math.round(m);       // поки не все завантажено — без подвоєння
    var key = a + '|' + b + '|' + m.toFixed(2); if (key === drawn) return; drawn = key;
    tx.globalAlpha = 1; tx.drawImage(pics[a], 0, 0, 1600, 900);
    if (m > .02) { tx.globalAlpha = m; tx.drawImage(pics[b], 0, 0, 1600, 900); }
  }
  function place(e) {   // на вузькому екрані на старті показуємо сцену дрібніше, щоб вивіска влізла цілою
    var rw = room.offsetWidth, w = root.clientWidth, k = Math.min(1, w / (rw * .62)), sc = k + (1 - k) * e;
    room.style.transform = k < 1 ? 'translate(-50%, -50%) translateX(' + (-.03 * (1 - e) * rw * sc).toFixed(1) + 'px) scale(' + sc.toFixed(4) + ')' : '';
  }
  function travel(dt) {
    // обліт іде сам, щойно блок зайшов на екран: одного свайпа досить; прокрутили назад — камера повертається
    var top = root.getBoundingClientRect().top / sticky.clientHeight, ready = pics.filter(Boolean).length;
    if (!going && top < .35) { waited += dt; if (ready > N * .4 || waited > (ready ? 1500 : 6000)) going = true; }
    else if (going && top > .8) { going = false; waited = 0; }
    tm = Math.max(0, Math.min(1, tm + (going ? dt / RUN : -dt / BACK)));
    pos = .5 - .5 * Math.cos(Math.PI * tm); pos = pos * .85 + tm * tm * (3 - 2 * tm) * .15;
    paint(); place(pos); base.style.visibility = ready || tm >= 1 ? '' : 'hidden';   // без спалаху фінального кадру до завантаження
    tc.style.opacity = Math.max(0, Math.min(1, (1 - pos) / .004)).toFixed(2);
    var want = on ? tm > .9 : tm >= 1;
    if (want && !on) { cur = prev = 0; moved = false; now = t0 = 0; shown = -1; draw(pages[front], 0, 0); mark(); }
    on = want; root.classList.toggle('is-on', on);
    power = Math.max(0, Math.min(1, power + (on ? dt / 1100 : -dt / 300)));
  }

  function frame() {
    var el = now - t0, P = moved && !CALM ? Math.min(1, el / TRANS) : 1;
    if (!CALM) {
      var n = Math.max(0, Math.floor((el - TRANS * .8) / TYPE)), key = n > len(cur) ? 1e6 + Math.floor(now / 380) % 2 : n;
      if (key !== shown) { shown = key; draw(pages[front], cur, n); }
    }
    gl.uniform1i(U.A, pages[1 - front].unit); gl.uniform1i(U.B, pages[front].unit); gl.uniform2f(U.R, W, H); gl.uniform2f(U.C, GLASS[0], GLASS[1]);
    gl.uniform1f(U.T, CALM ? 1.3 : now / 1000 % 600); gl.uniform1f(U.P, P); gl.uniform1f(U.W, BOW); gl.uniform1f(U.D, dpr); gl.uniform1f(U.O, power);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    // світло екрана на корпусі й столі
    var m = 1 - Math.abs(P * 2 - 1), f = CALM || power < 1 ? 0 : (Math.sin(now / 90) + Math.sin(now / 37)) * .012;
    var pw = power >= 1 ? 1 : power < .34 ? power * .5 : .17 + 2.1 * Math.sin(Math.min(1, (power - .34) / .66) * 2.72);
    light.style.opacity = (Math.min(1, GLOW * pw) * (1 + m * .9) + f).toFixed(3);
    list.forEach(function (x) { if (+x.dataset.i === cur) x.style.setProperty('--p', Math.min(1, el / hold(cur)).toFixed(3)); });
  }
  function tick(t) {
    if (!seen) return;
    var dt = Math.min(60, t - (last || t)); last = t;
    if (!CALM) { travel(dt); if (power < 1) { frame(); requestAnimationFrame(tick); return; } }
    if (!paused) { now += dt; if (now - t0 > hold(cur)) go(cur + 1); frame(); }
    requestAnimationFrame(tick);
  }
  function wake() { if (paused) { now = t0 + 7800; frame(); } }   // вибір слайда на паузі: одразу весь текст

  scr.onclick = function () { go(cur + 1); wake(); };
  list.forEach(function (k) { k.onclick = function () { go(+k.dataset.i); wake(); }; });
  pause.onclick = function () { paused = !paused; pause.innerHTML = paused ? ICON.play : ICON.pause; pause.setAttribute('aria-label', paused ? UI.play : UI.pause); };

  layout(); new ResizeObserver(layout).observe(stage);
  if (CALM) { on = true; power = 1; tc.remove(); root.classList.add('is-on', 'is-calm'); layout(); mark(); }
  else {
    var pre = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { load(); pre.disconnect(); } }, { rootMargin: '150% 0px' });
    pre.observe(root);
  }
  new IntersectionObserver(function (e) {
    var is = e[e.length - 1].isIntersecting;
    if (is && !seen) { seen = true; last = 0; requestAnimationFrame(tick); } else if (!is) seen = false;
  }).observe(root);
  new ResizeObserver(size).observe(cv);
  // кирилиця підвантажується лише за потреби — просимо її явно й перемальовуємо
  if (document.fonts) Promise.all(['400 20px "Press Start 2P"', '500 20px Handjet'].map(function (f) { return document.fonts.load(f, 'Пиво їєґ’ Beer 20 «»—'); })).then(redraw, function () {});
})();
