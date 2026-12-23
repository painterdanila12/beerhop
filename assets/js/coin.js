// «Франшиза»: объёмная монета на canvas (без библиотек). Цилиндр с рифлёным ребром в ортогональной проекции:
// грань — круг в аффинном преобразовании, ребро — четырёхугольники, видимые к зрителю. Сама покачивается,
// рядом с курсором слегка тянется к нему и наклоняется; при «уменьшении движения» — неподвижная.
(function () {
  var cv = document.querySelector('[data-coin]');
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d');
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var N = 96;                        // сегментов ребра
  var L = norm([-0.45, -0.7, 0.62]); // свет: сверху слева, спереди
  var W, H, R, T, dpr;
  var pos = { x: 0, y: 0 }, vel = { x: 0, y: 0 }, aim = { x: 0, y: 0 };
  var visible = false, raf = 0, t0 = performance.now();

  function norm(v) { var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function mix(a, b, k) { return 'rgb(' + [0, 1, 2].map(function (i) { return Math.round(a[i] + (b[i] - a[i]) * k); }).join(',') + ')'; }

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = cv.clientWidth; H = cv.clientHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    R = W / 3.3; T = R * 0.2;
  }

  // поворот: сначала вокруг Y, потом вокруг X
  function rot(v, rx, ry) {
    var cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx);
    var x1 = v[0] * cy + v[2] * sy, z1 = -v[0] * sy + v[2] * cy, y1 = v[1];
    return [x1, y1 * cx - z1 * sx, y1 * sx + z1 * cx];
  }

  var RIM_DARK = [122, 74, 0], RIM_LIGHT = [255, 214, 74];

  function draw(t) {
    var s = t / 1000;
    // покачивание + наклон к курсору
    var ry = 0.45 * Math.sin(s * 0.45) + 0.55 + pos.x / R * 0.9;
    var rx = 0.2 * Math.sin(s * 0.33) - 0.3 - pos.y / R * 0.9;
    var cx = W / 2 + pos.x, cy = H / 2 + pos.y + (still ? 0 : Math.sin(s * 0.8) * R * 0.04);

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    // тень на фоне
    var sh = ctx.createRadialGradient(cx + R * 0.15, cy + R * 1.18, 0, cx + R * 0.15, cy + R * 1.18, R * 0.9);
    sh.addColorStop(0, 'rgba(20,19,14,.2)'); sh.addColorStop(1, 'rgba(20,19,14,0)');
    ctx.save(); ctx.translate(cx + R * 0.15, cy + R * 1.18); ctx.scale(1, 0.2); ctx.translate(-(cx + R * 0.15), -(cy + R * 1.18));
    ctx.fillStyle = sh; ctx.beginPath(); ctx.arc(cx + R * 0.15, cy + R * 1.18, R * 0.9, 0, 7); ctx.fill(); ctx.restore();

    // ребро
    var front = rot([0, 0, 1], rx, ry)[2] >= 0 ? 1 : -1; // какая грань смотрит на нас
    for (var i = 0; i < N; i++) {
      var a = i / N * Math.PI * 2, b = (i + 1) / N * Math.PI * 2, m = (a + b) / 2;
      var n = rot([Math.cos(m), Math.sin(m), 0], rx, ry);
      if (n[2] <= 0) continue;
      var p = [rot([R * Math.cos(a), R * Math.sin(a), T / 2], rx, ry), rot([R * Math.cos(b), R * Math.sin(b), T / 2], rx, ry),
               rot([R * Math.cos(b), R * Math.sin(b), -T / 2], rx, ry), rot([R * Math.cos(a), R * Math.sin(a), -T / 2], rx, ry)];
      var k = 0.25 + 0.75 * Math.max(0, dot(n, L));
      if (i % 2) k *= 0.86; // рифление
      ctx.fillStyle = ctx.strokeStyle = mix(RIM_DARK, RIM_LIGHT, k);
      ctx.lineWidth = 0.6;
      ctx.beginPath();
      ctx.moveTo(cx + p[0][0], cy + p[0][1]);
      for (var j = 1; j < 4; j++) ctx.lineTo(cx + p[j][0], cy + p[j][1]);
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }

    // грань: единичный круг (радиус 100) в аффинном преобразовании
    var ex = rot([R / 100, 0, 0], rx, ry), ey = rot([0, R / 100, 0], rx, ry), c = rot([0, 0, front * T / 2], rx, ry);
    var fn = rot([0, 0, front], rx, ry), lit = Math.max(0, dot(fn, L));
    var flip = front < 0 ? -1 : 1; // обратная сторона: зеркалим, чтобы знак читался
    ctx.setTransform(dpr * ex[0] * flip, dpr * ex[1] * flip, dpr * ey[0], dpr * ey[1], dpr * (cx + c[0]), dpr * (cy + c[1]));

    var g = ctx.createRadialGradient(-35, -40, 0, -35, -40, 150);
    g.addColorStop(0, '#fff3b0'); g.addColorStop(0.35, '#ffd400'); g.addColorStop(0.75, '#f5b700'); g.addColorStop(1, '#c98800');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 100, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(70,40,0,' + (0.42 * (1 - lit)).toFixed(3) + ')'; ctx.fill();         // грань в тени
    var sx = Math.sin(ry * 1.6 + rx) * 80;                                                       // бегущий блик
    var sg = ctx.createLinearGradient(sx - 45, -100, sx + 45, 100);
    sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,252,225,.5)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sg; ctx.fill();
    ctx.lineWidth = 2.5; ctx.strokeStyle = 'rgba(255,240,180,.7)'; ctx.stroke();

    // внутренний ободок
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(150,95,0,.45)'; ctx.beginPath(); ctx.arc(0, 0, 76, 0, 7); ctx.stroke();
    ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(255,248,210,.55)'; ctx.beginPath(); ctx.arc(-1.2, -1.2, 73.5, 0, 7); ctx.stroke();

    // надпись по ободу, гравировкой: тёмные буквы и светлый край снизу-справа
    rimText(1.2, 1.2, 'rgba(255,246,200,.7)');
    rimText(0, 0, 'rgba(110,64,0,.78)');

    // выпуклый знак
    ctx.font = '800 112px Unbounded, "Arial Black", sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(120,70,0,.55)'; ctx.fillText('$', 4, 10);
    ctx.fillStyle = 'rgba(255,250,215,.85)'; ctx.fillText('$', -3, 3);
    var tg = ctx.createLinearGradient(0, -60, 0, 60);
    tg.addColorStop(0, '#ffd84a'); tg.addColorStop(1, '#d99a00');
    ctx.fillStyle = tg; ctx.fillText('$', 0, 6);
  }

  // надпись по кругу: буквы с равным шагом по всей окружности, читается по часовой стрелке
  var RIM = 'beerhop — обирай якісне  •  beerhop — обирай якісне  •  ';
  var RIM_R = 88, rimW = null;
  function rimText(ox, oy, color) {
    ctx.font = '700 12.5px Unbounded, "Arial Black", sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    if (!rimW) {
      var w = [], sum = 0;
      for (var i = 0; i < RIM.length; i++) { w.push(ctx.measureText(RIM[i]).width); sum += w[i]; }
      rimW = { w: w, k: (Math.PI * 2 * RIM_R) / sum }; // растянуть строку ровно на окружность
    }
    ctx.fillStyle = color;
    var a = -Math.PI / 2 - (rimW.w[0] * rimW.k / RIM_R) / 2; // первая буква — сверху
    for (var j = 0; j < RIM.length; j++) {
      var step = rimW.w[j] * rimW.k / RIM_R;
      var m = a + step / 2;
      if (RIM[j] !== ' ') {
        ctx.save(); ctx.translate(ox + Math.cos(m) * RIM_R, oy + Math.sin(m) * RIM_R); ctx.rotate(m + Math.PI / 2);
        ctx.fillText(RIM[j], 0, 0); ctx.restore();
      }
      a += step;
    }
  }
  // шрифт с кириллицей мог ещё не загрузиться: после загрузки пересчитать ширины букв
  if (document.fonts && document.fonts.load) {
    document.fonts.load('700 12.5px Unbounded', 'обирай якісне beerhop').then(function () { rimW = null; if (still) draw(0); });
  }

  function frame(t) {
    // пружина к цели
    vel.x = (vel.x + (aim.x - pos.x) * 0.07) * 0.8;
    vel.y = (vel.y + (aim.y - pos.y) * 0.07) * 0.8;
    pos.x += vel.x; pos.y += vel.y;
    draw(t - t0);
    raf = visible ? requestAnimationFrame(frame) : 0;
  }

  // магнит: в радиусе ~2.6R монета тянется к курсору, чем ближе — тем сильнее
  function onMove(e) {
    var r = cv.getBoundingClientRect();
    var dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
    var d = Math.hypot(dx, dy), zone = R * 2.6;
    if (d < zone) {
      var f = 1 - d / zone, max = R * 0.4;
      aim.x = Math.max(-max, Math.min(max, dx * 0.35 * f));
      aim.y = Math.max(-max, Math.min(max, dy * 0.35 * f));
    } else { aim.x = aim.y = 0; }
  }

  size();
  if (still) {
    var once = function () { draw(0); };
    once(); window.addEventListener('resize', function () { size(); once(); });
    if (document.fonts) document.fonts.ready.then(once);
    return;
  }
  window.addEventListener('resize', size);
  window.addEventListener('pointermove', onMove, { passive: true });
  document.documentElement.addEventListener('pointerleave', function () { aim.x = aim.y = 0; });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (en) {
      visible = en[0].isIntersecting;
      if (visible && !raf) raf = requestAnimationFrame(frame);
    }).observe(cv);
  } else { visible = true; raf = requestAnimationFrame(frame); }
})();
