// beerhop.top — карта доставки: магазины, три кольца зон, проверка адреса кликом.
(function () {
  var el = document.getElementById('bh-map');
  var dataEl = document.getElementById('map-data');
  if (!el || !dataEl || !window.L) return;

  var D = JSON.parse(dataEl.textContent);
  var T = D.t;
  var side = el.parentElement.querySelector('.mapbox__side');
  var checkEl = side.querySelector('[data-mapcheck]');

  // стиль колец: от дальнего к ближнему
  var STYLE = {
    paid:  { color: '#9b9b95', weight: 1.5, dashArray: '4 6', fillColor: '#c9c9c4', fillOpacity: 0.08 },
    cheap: { color: '#ffd400', weight: 1.5, dashArray: '4 6', fillColor: '#ffd400', fillOpacity: 0.12 },
    free:  { color: '#ffd400', weight: 2.5, fillColor: '#ffd400', fillOpacity: 0.30 }
  };

  var map = L.map(el, {
    center: [50.45, 30.52], zoom: 11, minZoom: 9, maxZoom: 16,
    zoomControl: false, scrollWheelZoom: false, attributionControl: true
  });
  L.control.zoom({ position: 'bottomright' }).addTo(map);
  // тёмная подложка Esri (без ключа) + слой подписей
  var ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/';
  L.tileLayer(ESRI + 'World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 16, maxNativeZoom: 16,
    attribution: 'Tiles &copy; Esri &mdash; Esri, HERE, Garmin, &copy; OpenStreetMap contributors'
  }).addTo(map);
  L.tileLayer(ESRI + 'World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', { maxZoom: 16, maxNativeZoom: 16 }).addTo(map);
  // колесо мыши — только после клика по карте, чтобы страница прокручивалась свободно
  map.on('click', function () { map.scrollWheelZoom.enable(); });
  el.addEventListener('mouseleave', function () { map.scrollWheelZoom.disable(); });

  var rings = L.layerGroup().addTo(map);
  var markers = {};
  var current = null;
  var checkMarker = null;
  var anim = null;

  function zonesOf(loc) { return loc.zones || D.zones; }
  function km(m) { return (m / 1000).toFixed(1).replace(/\.0$/, ''); }
  function fill(tpl, o) { return tpl.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function pinIcon(loc, active) {
    var cls = 'pin' + (loc.online ? ' pin--on' : ' pin--off') + (active ? ' is-active' : '') + (loc.demo ? ' pin--demo' : '');
    return L.divIcon({ className: cls, html: '<span></span>', iconSize: [30, 30], iconAnchor: [15, 15] });
  }

  function tipHtml(loc) {
    var h = '<strong>' + esc(loc.name) + '</strong>';
    if (loc.demo) h += ' <em>' + esc(T.demo) + '</em>';
    if (!loc.online) h += '<br><span>' + esc(T.classic_tip) + '</span>';
    return h;
  }

  D.locs.forEach(function (loc) {
    var m = L.marker([loc.lat, loc.lng], { icon: pinIcon(loc, false), keyboard: true, title: loc.name, riseOnHover: true });
    m.bindTooltip(tipHtml(loc), { direction: 'top', offset: [0, -16], className: 'maptip' });
    m.on('click', function (e) { L.DomEvent.stopPropagation(e); select(loc, true); });
    m.addTo(map);
    markers[loc.id] = m;
  });

  function setLegend(loc) {
    zonesOf(loc).forEach(function (z) {
      var s = side.querySelector('[data-zone-km="' + z.key + '"]');
      if (s) s.textContent = fill(T.upto, { km: km(z.radius_m) });
    });
  }

  // кольца вырастают от магазина
  function drawRings(loc) {
    rings.clearLayers();
    if (anim) cancelAnimationFrame(anim);
    if (!loc.online) return;
    var zs = zonesOf(loc).slice().sort(function (a, b) { return b.radius_m - a.radius_m; });
    var circles = zs.map(function (z) {
      var c = L.circle([loc.lat, loc.lng], L.extend({ radius: 1, interactive: false }, STYLE[z.key] || STYLE.paid));
      rings.addLayer(c);
      return { c: c, r: z.radius_m };
    });
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var t0 = performance.now(), dur = reduce ? 1 : 900;
    (function step(now) {
      var p = Math.min(1, (now - t0) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      circles.forEach(function (o, i) {
        var lag = (circles.length - 1 - i) * 0.15; // дальние кольца чуть позже
        var q = Math.max(0, Math.min(1, (e - lag * (1 - e)) ));
        o.c.setRadius(Math.max(1, o.r * q));
      });
      if (p < 1) anim = requestAnimationFrame(step);
    })(t0);
  }

  function select(loc, fly) {
    if (current) markers[current.id].setIcon(pinIcon(current, false));
    current = loc;
    markers[loc.id].setIcon(pinIcon(loc, true));
    side.querySelectorAll('[data-loc]').forEach(function (b) {
      b.classList.toggle('is-active', b.getAttribute('data-loc') === loc.id);
    });
    drawRings(loc);
    setLegend(loc);
    if (fly) {
      if (loc.online) {
        var maxR = Math.max.apply(null, zonesOf(loc).map(function (z) { return z.radius_m; }));
        var b = L.latLng(loc.lat, loc.lng).toBounds(maxR * 2);
        map.flyToBounds(b, { padding: [24, 24], duration: 0.8 });
      } else {
        map.flyTo([loc.lat, loc.lng], 14, { duration: 0.8 });
      }
    }
  }

  // проверка адреса: клик по карте
  var ZONE_RANK = {};
  D.zones.forEach(function (z, i) { ZONE_RANK[z.key] = i; });

  map.on('click', function (e) {
    var best = null, nearest = null;
    D.locs.forEach(function (loc) {
      if (!loc.online) return;
      var d = map.distance(e.latlng, [loc.lat, loc.lng]);
      if (!nearest || d < nearest.d) nearest = { loc: loc, d: d };
      var zs = zonesOf(loc).slice().sort(function (a, b) { return a.radius_m - b.radius_m; });
      for (var i = 0; i < zs.length; i++) {
        if (d <= zs[i].radius_m) {
          var rank = ZONE_RANK[zs[i].key] != null ? ZONE_RANK[zs[i].key] : i;
          if (!best || rank < best.rank || (rank === best.rank && d < best.d)) best = { loc: loc, zone: zs[i], rank: rank, d: d };
          break;
        }
      }
    });
    if (checkMarker) map.removeLayer(checkMarker);
    checkMarker = L.marker(e.latlng, {
      icon: L.divIcon({ className: 'pin pin--check', html: '<span></span>', iconSize: [22, 22], iconAnchor: [11, 11] }),
      interactive: false
    }).addTo(map);

    var html;
    if (best) {
      html = '<span class="mapcheck__zone mapcheck__zone--' + best.zone.key + '"></span>' +
        esc(fill(T.result, { zone: T.zones[best.zone.key] || best.zone.key, name: best.loc.name, km: km(best.d) }));
      if (best.zone.price) html += ' · <b>' + esc(best.zone.price) + '</b>';
      if (best.loc.order_url) html += '<a class="btn btn--yellow btn--sm" href="' + esc(best.loc.order_url) + '">' + esc(T.order) + ' →</a>';
      if (!current || current.id !== best.loc.id) select(best.loc, false);
    } else if (nearest) {
      html = esc(fill(T.outside, { name: nearest.loc.name, km: km(nearest.d) }));
    }
    checkEl.innerHTML = html;
    checkEl.classList.add('is-result');
  });

  side.querySelectorAll('[data-loc]').forEach(function (b) {
    b.addEventListener('click', function () {
      var id = b.getAttribute('data-loc');
      var loc = D.locs.filter(function (l) { return l.id === id; })[0];
      if (loc) {
        select(loc, true);
        if (window.innerWidth <= 900) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  });

  // первая точка с доставкой (не пример) — выбрана сразу
  var first = D.locs.filter(function (l) { return l.online && !l.demo; })[0] || D.locs.filter(function (l) { return l.online; })[0];
  // показать все точки, потом выбрать первую
  var all = L.latLngBounds(D.locs.map(function (l) { return [l.lat, l.lng]; }));
  if (all.isValid()) map.fitBounds(all.pad(0.35));
  if (first) setTimeout(function () { select(first, false); }, 300);

  // карта в скрытом/анимированном блоке — пересчитать размер, когда появится
  setTimeout(function () { map.invalidateSize(); }, 400);
  window.addEventListener('resize', function () { map.invalidateSize(); });
})();
