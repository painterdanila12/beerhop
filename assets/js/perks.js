// Тезисы вокруг келиха: мышь — открыть при наведении и закрыть при уходе, палец и клавиатура — по нажатию.
(function () {
  var perks = [].slice.call(document.querySelectorAll('[data-perk]'));
  function set(perk, open) {
    perk.classList.toggle('is-open', open);
    perk.querySelector('button').setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function only(perk) { perks.forEach(function (p) { set(p, p === perk); }); }

  perks.forEach(function (perk) {
    var mouse = false;
    perk.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') only(perk); });
    perk.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') set(perk, false); });
    perk.addEventListener('pointerdown', function (e) { mouse = e.pointerType === 'mouse'; });
    perk.querySelector('button').addEventListener('click', function (e) {
      if (mouse && e.detail) return; // мышью уже открыто наведением
      only(perk.classList.contains('is-open') ? null : perk);
    });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') only(null); });
})();
