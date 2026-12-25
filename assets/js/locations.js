/* «Наші локації»: натиснута «Обрати магазин» жовтіє, доки сторінка їде до вітрин (прокрутка — звичайний якір). */
(function () {
  var b = document.querySelector('a.tube');
  if (!b) return;
  b.addEventListener('click', function () {
    b.classList.add('hit');
    setTimeout(function () { b.classList.remove('hit'); }, 1100);
  });
})();
