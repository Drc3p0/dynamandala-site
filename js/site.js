(function () {
  'use strict';
  // Mobile menu
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Lightbox for .g-item links (images and self-hosted videos)
  var lb = document.getElementById('lightbox');
  if (!lb) return;
  var stage = lb.querySelector('.lb-stage');
  var items = [];
  var index = 0;

  function collect() {
    items = Array.prototype.slice.call(document.querySelectorAll('.g-item'));
  }

  function render() {
    var el = items[index];
    if (!el) return;
    stage.innerHTML = '';
    if (el.dataset.type === 'video') {
      var v = document.createElement('video');
      v.src = el.getAttribute('href');
      v.poster = el.dataset.poster || '';
      v.controls = true;
      v.autoplay = true;
      v.playsInline = true;
      stage.appendChild(v);
    } else {
      var img = document.createElement('img');
      img.src = el.getAttribute('href');
      img.alt = (el.querySelector('img') || {}).alt || '';
      stage.appendChild(img);
      if (el.dataset.caption) {
        var cap = document.createElement('figcaption');
        cap.textContent = el.dataset.caption;
        stage.appendChild(cap);
      }
    }
    lb.querySelector('.lb-prev').style.visibility = items.length > 1 ? '' : 'hidden';
    lb.querySelector('.lb-next').style.visibility = items.length > 1 ? '' : 'hidden';
  }

  function open(i) {
    collect();
    index = i;
    lb.hidden = false;
    document.body.classList.add('lb-open');
    render();
    lb.querySelector('.lb-close').focus();
  }

  function close() {
    lb.hidden = true;
    document.body.classList.remove('lb-open');
    stage.innerHTML = '';
    if (items[index]) items[index].focus();
  }

  function step(d) {
    index = (index + d + items.length) % items.length;
    render();
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest('.g-item');
    if (!a) return;
    e.preventDefault();
    collect();
    open(items.indexOf(a));
  });
  lb.querySelector('.lb-close').addEventListener('click', close);
  lb.querySelector('.lb-prev').addEventListener('click', function () { step(-1); });
  lb.querySelector('.lb-next').addEventListener('click', function () { step(1); });
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (lb.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });

  // Touch swipe inside the lightbox
  var sx = null;
  lb.addEventListener('touchstart', function (e) { sx = e.changedTouches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx;
    if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
    sx = null;
  }, { passive: true });
})();
