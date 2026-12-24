/* «Доставка»: питання до котика. Привітання зникає, на його місці відповідь; повторне натискання повертає привітання. */
(function () {
  var box = document.querySelector('[data-cat]');
  if (!box) return;
  var hi = box.querySelector('.dl-say--hi'), say = box.querySelector('.dl-say--a');
  var all = Array.prototype.slice.call(box.querySelectorAll('.dl-asks button'));
  all.forEach(function (b) {
    b.addEventListener('click', function () {
      var on = b.getAttribute('aria-pressed') !== 'true';
      all.forEach(function (x) { x.setAttribute('aria-pressed', String(on && x === b)); });
      hi.hidden = on; say.hidden = !on;
      if (!on) return;
      say.querySelector('b').textContent = b.textContent;
      say.querySelector('span').textContent = b.dataset.a;
      say.classList.remove('is-pop'); void say.offsetWidth; say.classList.add('is-pop');
    });
  });
})();
