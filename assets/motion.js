/* 期末救急 · quiet motion edition. No network. Progressive enhancement. */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mobile = window.matchMedia && window.matchMedia('(max-width:640px)').matches;

  // A. Chapter note index: existing points only, never inventing new knowledge.
  function chapterMarker(section) {
    if (section.querySelector(':scope > .study-index')) return;
    var pts = Array.prototype.filter.call(section.querySelectorAll('.pt'), function (p) { return p.closest('.blk') && p.querySelector('.pt-k') && p.querySelector('.pt-v'); });
    if (!pts.length) return;
    var nav = document.createElement('div');
    nav.className = 'study-index';
    nav.setAttribute('aria-label', '本章速记，顺序与原内容一致');
    pts.forEach(function (p, i) {
      var code = ('0' + (i + 1)).slice(-2);
      var label = p.querySelector('.pt-k').textContent.replace(/\s+/g,' ').trim();
      var a = document.createElement('a');
      a.href = '#' + (p.id || (p.id = 'point-' + (section.id || 'note') + '-' + code));
      a.dataset.point = code;
      var n = document.createElement('span'); n.textContent = code;
      a.appendChild(n); a.appendChild(document.createTextNode(label));
      nav.appendChild(a);
    });
    var first = section.children[0];
    section.insertBefore(nav, first);
  }
  document.querySelectorAll('.ls, .ch, .fx-ch').forEach(chapterMarker);

  // B. Light scroll appearance below the fold (no delay for first viewport).
  if (!reduce && 'IntersectionObserver' in window) {
    var reveal = document.querySelectorAll('main > h2, main > .cards, main > .card, main > .box, main > details.qa, .ch > .blk, .fx-ch');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('motion-in');
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.12 });
    reveal.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight + 80) return;
      el.classList.add('motion-reveal');
      io.observe(el);
    });
  }

  // C. Page top subtle progress line; only transform updated at scroll, no rerun of layout.
  var rail = document.createElement('div');
  rail.setAttribute('aria-hidden','true');
  rail.style.cssText = 'position:fixed;top:0;left:0;right:0;height:2px;z-index:100;pointer-events:none;background:linear-gradient(90deg,var(--brand),var(--brand));transform:scaleX(0);transform-origin:0 50%;opacity:.65;display:none';
  document.body.appendChild(rail);
  var ticking = false;
  function railUpdate() {
    ticking = false;
    var max = root.scrollHeight - window.innerHeight;
    if (max <= 0) { rail.style.display = 'none'; return; }
    rail.style.display = 'block';
    rail.style.transform = 'scaleX(' + Math.min(1, Math.max(0, window.scrollY / max)) + ')';
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; window.requestAnimationFrame(railUpdate); } }, { passive: true });
  window.addEventListener('resize', railUpdate, { passive: true });
  railUpdate();

  // D. Navigation feedback: return-to-top button compresses once and jumps; restore after 180ms.
  var topBtn = document.querySelector('.fab button');
  if (topBtn) topBtn.addEventListener('click', function () {
    topBtn.style.transform = 'translateY(4px) scale(.92)';
    window.setTimeout(function () { topBtn.style.transform = ''; }, 200);
  });

  // E. Answer feedback: mark only the clicked option, reveal details with instant feedback (100ms).
  document.querySelectorAll('.jopt').forEach(function (b) {
    b.addEventListener('pointerdown', function () { b.style.transform = 'scale(.985)'; }, { passive: true });
    b.addEventListener('pointerup', function () { b.style.transform = ''; }, { passive: true });
    b.addEventListener('pointerleave', function () { b.style.transform = ''; }, { passive: true });
    b.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') b.click(); });
  });

  // F. Native details: give a short opening motion via CSS only. Keep global / open all untouched.

  // G. Cover deck (home only) : front/rotate deck, an accessible alternative to Android InfiniteCards.
  var deck = document.querySelector('.deck');
  if (deck) {
    var cards = Array.prototype.slice.call(deck.querySelectorAll('.cover-card'));
    var countEl = deck.querySelector('.deck-page');
    var dots = Array.prototype.slice.call(deck.querySelectorAll('.deck-dot'));
    var order = cards.slice();
    var busy = false, index = 0;
    function paint() {
      order.forEach(function (c, i) {
        var depth = (i - index + order.length) % order.length;
        c.style.zIndex = String(30 - depth);
        c.dataset.depth = String(depth);
        c.style.transform = depth === 0 ? '' : null;
        c.style.opacity = depth === 0 ? '' : null;
        c.style.pointerEvents = depth === 0 ? '' : 'none';
        c.setAttribute('aria-hidden', depth === 0 ? 'false' : 'true');
        c.tabIndex = depth === 0 ? 0 : -1;
      });
      if (countEl) countEl.textContent = ('0' + (index+1)).slice(-2) + ' / ' + ('0' + order.length).slice(-2);
      dots.forEach(function (d, i) { d.classList.toggle('on', i === index); });
      var main = deck.querySelector('.deck-main');
      if (main && order[index]) main.style.minHeight = Math.max(232, order[index].scrollHeight + 22) + 'px';
    }
    function step(dir, shuffle) {
      if (busy || order.length < 2) return;
      busy = true;
      var old = order[index];
      index = shuffle ? Math.floor(Math.random() * order.length) : (index + dir + order.length) % order.length;
      var next = order[index];
      if (old === next) { busy = false; return; }
      if (reduce) { paint(); busy = false; return; }
      old.classList.add('deck-leaving');
      next.classList.add('deck-enter');
      window.setTimeout(function () {
        order.splice(order.indexOf(next), 1);
        if (dir < 0 || shuffle) order.splice(1, 0, next); else order.push(next);
        // the clicked deck card becomes first in visual z-order
        paint();
        next.classList.remove('deck-enter');
        old.classList.remove('deck-leaving');
        window.setTimeout(function () { busy = false; }, 300);
      }, 190);
    }
    deck.querySelectorAll('[data-deck-step]').forEach(function (b) {
      b.addEventListener('click', function () { step(Number(b.dataset.deckStep || 1)); });
    });
    var sh = deck.querySelector('[data-deck-shuffle]');
    if (sh) sh.addEventListener('click', function () { step(1, true); });
    // Keyboard left / right on the current card.
    deck.addEventListener('keydown', function (e) {
      if (document.activeElement && document.activeElement.closest('.cover-card')) {
        if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
      }
    });
    cards.forEach(function (c, i) {
      // Avoid pointer activation of stacked hidden cards.
      c.addEventListener('click', function (e) {
        if (i !== index) e.preventDefault();
      });
      var r = c.getBoundingClientRect();
      if (r.top < window.innerHeight + 80) c.classList.add('in-view');
    });
    window.addEventListener('resize', function () { if (!busy) paint(); }, { passive: true });
    paint();
  }

  // H. Rapid review presentation: only for 概率论及数据库 quick-read of existing content.
  // If the user asked to retain full text, this is a *reading window*. All blocks stay in source.
  // Button in topbar is optional, no automatic hiding.


  // JavaWeb judgment questions: bind when the bundle is mobile single-file (no inline page JS).
  document.querySelectorAll('.jq-tf').forEach(function(group){
    if(group.dataset.tfBound)return; group.dataset.tfBound='1';
    var q=group.closest('.jq');
    group.querySelectorAll('.jopt').forEach(function(btn){
      btn.addEventListener('click',function(){
        var ok=btn.getAttribute('data-ok')==='1';
        group.querySelectorAll('.jopt').forEach(function(b){b.classList.remove('ok','no');});
        btn.classList.add(ok?'ok':'no');
        var right=group.querySelector('.jopt[data-ok="1"]');
        if(!ok && right)right.classList.add('ok');
        var ans=q&&q.querySelector('.jq-ans');if(ans)ans.hidden=false;
      });
    });
  });

})();
