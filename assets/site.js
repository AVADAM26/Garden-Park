/* Garden Park Guest House · Entwurf 2027 */
(function () {
  var root = document.documentElement;

  // Hell/Dunkel, Wahl wird gespeichert
  var themeBtn = document.querySelector('.theme-toggle');
  function isDark() {
    var t = root.dataset.theme;
    if (t) return t === 'dark';
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  }
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var next = isDark() ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('gp-theme', next); } catch (e) {}
  });

  // Menü auf dem Handy
  var menuBtn = document.querySelector('.menu-toggle');
  var nav = document.getElementById('main-nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open);
      menuBtn.setAttribute('aria-label', open ? menuBtn.dataset.labelClose : menuBtn.dataset.labelOpen);
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Kopf mit Schatten, Eule und Buchungsknopf erscheinen beim Scrollen
  var header = document.querySelector('.site-header');
  var toTop = document.querySelector('.to-top');
  var mobileBook = document.querySelector('.mobile-book');
  var facts = document.querySelector('.facts');
  var roomsMore = document.getElementById('rooms-more'), bookBox = document.getElementById('book'), giftBox = document.getElementById('gift-vouchers');
  var heroLogo = document.querySelector('.logo-hero');
  var ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header) {
      header.classList.toggle('scrolled', y > 10);
      header.style.setProperty('--hb', Math.min(1, Math.max(0, y / 90)).toFixed(3));
      // kleines Logo erst, wenn das grosse Logo im Foto unter der Leiste verschwindet (nie beide gleichzeitig)
      var hl = 1;
      if (heroLogo) { var lb = heroLogo.getBoundingClientRect().bottom, hb = header.getBoundingClientRect().bottom; hl = Math.min(1, Math.max(0, (hb + 4 - lb) / 28)); }
      header.style.setProperty('--hl', hl.toFixed(3));
    }
    if (toTop && !toTop.classList.contains('fly')) toTop.classList.toggle('show', y > 700);
    // Mitfahrender Buchungsknopf erst, wenn Begrüssung (mit eigenem Knopf) und Faktenleiste oben weg sind
    if (mobileBook) {
      var vh = window.innerHeight, own = false;
      // eigene Buchungsknöpfe auf dem Bildschirm: offene Zimmerdetails, Kasten „Direkt buchen“
      [roomsMore && roomsMore.classList.contains('open') ? roomsMore : null, bookBox, giftBox].forEach(function (el) {
        if (el) { var r = el.getBoundingClientRect(); if (r.top < vh - 60 && r.bottom > 70) own = true; }
      });
      mobileBook.classList.toggle('show', !own && (facts ? facts.getBoundingClientRect().bottom < 70 : y > 500));
    }
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });
  onScroll();

  // Back to Top: der Waldkauz blinzelt ab und zu und fliegt beim Klick nach oben
  if (toTop) {
    setInterval(function () {
      if (!toTop.classList.contains('show')) return;
      toTop.classList.add('blink');
      setTimeout(function () { toTop.classList.remove('blink'); }, 300);
    }, 4200);
    toTop.addEventListener('click', function () {
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (reduce) { window.scrollTo(0, 0); return; }
      toTop.classList.add('fly');
      window.scrollTo({ top: 0, behavior: 'smooth' });
      setTimeout(function () {
        toTop.classList.remove('fly', 'show');
      }, 1200);
    });
  }

  // Titelbild: immer so viel vom Haus wie möglich zeigen, unten bis knapp unter die Hände (84 % der Bildhöhe)
  var heroImg = document.querySelector('.hero-img');
  function fitHero() {
    if (!heroImg || !heroImg.naturalWidth) return;
    var hero = heroImg.parentNode;
    var W = hero.clientWidth, H = hero.clientHeight;
    var r = heroImg.naturalWidth / heroImg.naturalHeight;
    var TOP = 0.06, BOTTOM = 0.84;                 // sichtbarer Bereich: Dach bis knapp unter die Hände
    var maxIh = H / (BOTTOM - TOP);                 // nie stärker zoomen als nötig
    var Ih = Math.max(H, W / r);
    if (Ih > maxIh) {                               // sehr breiter Bildschirm: Foto nicht strecken, Seiten weich ausblenden
      Ih = maxIh;
      heroImg.classList.add('framed');
      heroImg.style.width = (Ih * r) + 'px';
    } else {
      heroImg.classList.remove('framed');
      heroImg.style.width = '';
    }
    var p = Ih <= H + 1 ? 0.5 : Math.min(1, Math.max(0, (BOTTOM * Ih - H) / (Ih - H)));
    heroImg.style.objectPosition = '50% ' + (p * 100).toFixed(1) + '%';
  }
  if (heroImg) {
    if (heroImg.complete) fitHero(); else heroImg.addEventListener('load', fitHero);
    window.addEventListener('resize', fitHero, { passive: true });
  }

  // Buchungsknopf oben: Daten im Link immer auf heute und morgen setzen
  document.querySelectorAll('[data-direct-booking]').forEach(function (a) {
    function iso(d) { return d.toISOString().slice(0, 10); }
    var d1 = new Date(), d2 = new Date(Date.now() + 864e5);
    a.href = a.href.replace(/%22checkInDate%22:%22[0-9-]+%22/, '%22checkInDate%22:%22' + iso(d1) + '%22')
                   .replace(/%22checkOutDate%22:%22[0-9-]+%22/, '%22checkOutDate%22:%22' + iso(d2) + '%22');
  });

  // Video erst beim Klick laden (schneller, keine YouTube-Cookies vorher)
  document.querySelectorAll('.video-facade').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-yt');
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      f.title = btn.dataset.title || 'Garden Park Guest House';
      f.allow = 'autoplay; encrypted-media; picture-in-picture';
      f.allowFullscreen = true;
      btn.appendChild(f);
      btn.querySelector('.play').remove();
    }, { once: true });
  });

  // Aktiven Menüpunkt markieren
  var links = nav ? Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]')) : [];
  if ('IntersectionObserver' in window && links.length) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.toggle('active', a.getAttribute('href') === '#' + en.target.id); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    links.forEach(function (a) { var s = document.querySelector(a.getAttribute('href')); if (s) obs.observe(s); });
  }
})();

// Handy und Tablet (kein Hover): Goldkacheln glänzen einmal, wenn sie ins Bild kommen, und bei jedem Antippen
(function () {
  if (!window.matchMedia || !matchMedia('(hover: none)').matches) return;
  var cards = document.querySelectorAll('.gold-card, .quote');
  function shine(el) {
    el.classList.remove('shine'); void el.offsetWidth;
    el.classList.add('shine');
    setTimeout(function () { el.style.transition = 'none'; el.classList.remove('shine'); void el.offsetWidth; el.style.transition = ''; }, 1400);
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { setTimeout(function () { shine(e.target); }, 250); io.unobserve(e.target); } });
    }, { threshold: 0.6 });
    cards.forEach(function (c) { io.observe(c); });
  }
  cards.forEach(function (c) { c.addEventListener('touchstart', function () { shine(c); }, { passive: true }); });
})();

// Handy: Bereiche auf- und zuklappen
document.querySelectorAll('.m-toggle').forEach(function (btn) {
  var box = document.getElementById(btn.getAttribute('aria-controls'));
  if (!box) return;
  btn.addEventListener('click', function () {
    var open = box.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = open ? btn.dataset.labelClose : btn.dataset.labelOpen;
    if (!open) { var sec = btn.closest('section'); if (sec && sec.getBoundingClientRect().top < 0) sec.scrollIntoView({ block: 'start' }); }
  });
  // Angebote: der angeschnittene Vorgeschmack öffnet beim Antippen
  if (box.classList.contains('offers-grid')) {
    box.addEventListener('click', function (e) { if (!box.classList.contains('open') && !e.target.closest('a')) btn.click(); });
    // Computer: zugeklappt bis unter das grosse Angebot plus ein Stück vom Saisonbild
    var peek = function () {
      var f = box.querySelector('.offer-feature');
      if (f) box.style.setProperty('--offers-peek', (f.offsetHeight + 24 + 260) + 'px');
    };
    peek(); window.addEventListener('resize', peek); window.addEventListener('load', peek);
  }
});

// Sprachwahl: schliessen bei Klick daneben oder Escape
(function () {
  var d = document.querySelector('.nav-lang'); if (!d) return;
  document.addEventListener('click', function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && d.open) { d.open = false; d.querySelector('summary').focus(); } });
})();

// Good to know: eine Zeile anklicken zeigt ihren Text, immer genau eine ist offen
(function () {
  var list = document.getElementById('gtk-list'); if (!list) return;
  var rows = list.querySelectorAll('.gtk-row');
  rows.forEach(function (row) {
    var btn = row.querySelector('button');
    btn.addEventListener('click', function () {
      rows.forEach(function (r) {
        var b = r.querySelector('button'), on = r === row;
        r.classList.toggle('active', on);
        b.setAttribute('aria-expanded', on ? 'true' : 'false');
        document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
      });
    });
  });
})();

// Galerie einschieben und Bewertungen hochzählen, nur wenn keine reduzierte Bewegung gewünscht ist.
// Ist der Bereich länger als 3 Sekunden ausser Sicht, startet alles beim nächsten Mal frisch.
(function () {
  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var RESET_MS = 3000;
  function visible(el) { var r = el.getBoundingClientRect(); return r.bottom > 0 && r.top < window.innerHeight; }
  function whenAway(el, onReset) {
    var timer = null;
    function look() {
      if (visible(el)) { clearTimeout(timer); timer = null; }
      else if (!timer) { timer = setTimeout(function () { timer = null; if (!visible(el)) onReset(); }, RESET_MS); }
    }
    window.addEventListener('scroll', look, { passive: true });
    look();
  }

  var g = document.querySelector('.gallery');
  if (g) {
    var imgs = g.querySelectorAll('img');
    g.classList.add('slide');
    // Nicht mit IntersectionObserver: der Vorhang (clip-path) macht das Foto für ihn unsichtbar
    imgs.forEach(function (im, i) { im.style.transitionDelay = (i % 3) * 0.25 + 's'; });
    function reveal() {
      var h = window.innerHeight;
      imgs.forEach(function (im) {
        if (im.classList.contains('in')) return;
        var r = im.getBoundingClientRect();
        if (r.height && r.top < h * 0.9 && r.bottom > 0) im.classList.add('in');
      });
    }
    window.addEventListener('scroll', reveal, { passive: true });
    window.addEventListener('resize', reveal);
    document.addEventListener('click', function () { setTimeout(reveal, 60); });
    reveal();
    whenAway(g, function () {
      imgs.forEach(function (im) { im.style.transition = 'none'; im.classList.remove('in'); });
      void g.offsetWidth;
      imgs.forEach(function (im) { im.style.transition = ''; });
    });
  }

  // Weitere Elemente mit demselben Vorhang (z. B. das Motto bei den Gastgebern)
  document.querySelectorAll('.curtain').forEach(function (el) {
    el.classList.add('slide');
    function look() { var r = el.getBoundingClientRect(); if (!el.classList.contains('in') && r.height && r.top < window.innerHeight * 0.9 && r.bottom > 0) el.classList.add('in'); }
    window.addEventListener('scroll', look, { passive: true }); look();
    whenAway(el, function () { el.style.transition = 'none'; el.classList.remove('in'); void el.offsetWidth; el.style.transition = ''; });
  });

  var sc = document.querySelector('.score'); if (!sc) return;
  var nums = [];
  var big = sc.querySelector('.score-num'); if (big) nums.push(big);
  sc.querySelectorAll('.score-bars dd b').forEach(function (b) { nums.push(b); });
  var targets = nums.map(function (n) { return n.textContent; });
  var started = false, raf = 0;
  function zero() {
    cancelAnimationFrame(raf);
    nums.forEach(function (n, i) { n.textContent = targets[i].replace(/[0-9]/g, '0'); });
    sc.classList.add('wait'); started = false;
  }
  function start() {
    if (started) return; started = true;
    void sc.offsetWidth; sc.classList.remove('wait');
    var t0 = performance.now(), dur = 1600;
    (function step(t) {
      var k = Math.min(1, Math.max(0, (t - t0) / dur)), e = 1 - Math.pow(1 - k, 3);
      nums.forEach(function (n, i) {
        var txt = targets[i], sep = txt.indexOf(',') > -1 ? ',' : '.';
        var val = parseFloat(txt.replace(',', '.')), dec = (txt.split(/[.,]/)[1] || '').length;
        n.textContent = k < 1 ? (val * e).toFixed(dec).replace('.', sep) : txt;
      });
      if (k < 1) raf = requestAnimationFrame(step);
    })(t0);
  }
  function inView() { var r = sc.getBoundingClientRect(); return r.top < window.innerHeight * 0.85 && r.bottom > 0; }
  function check() { if (!started && inView()) start(); }
  zero();
  window.addEventListener('scroll', check, { passive: true });
  check();
  whenAway(sc, zero);
})();

// Zimmer: "More room details" klappt die ausführlichen Zimmerkarten auf, ein Klick auf ein Zimmer öffnet direkt dort
(function () {
  var sec = document.getElementById('rooms'), more = document.getElementById('rooms-more');
  var btn = sec && sec.querySelector('.rooms-toggle'); if (!more || !btn) return;
  function set(open) {
    more.classList.toggle('open', open); sec.classList.toggle('details-open', open); window.dispatchEvent(new Event('scroll'));
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = btn.getAttribute(open ? 'data-label-close' : 'data-label-open');
  }
  btn.addEventListener('click', function () {
    var open = !more.classList.contains('open'); set(open);
    if (!open) sec.scrollIntoView({ block: 'start' });
  });
  sec.querySelectorAll('.rooms-strip a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault(); set(true);
      var t = document.getElementById(a.getAttribute('data-room'));
      if (t) t.scrollIntoView({ block: 'center' });
    });
  });
  if (/^#room-/.test(location.hash)) { set(true); var t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView({ block: 'center' }); }
})();

// FAQ: weitere Fragen auf- und zuklappen
(function () {
  var list = document.getElementById('faq-list'), btn = document.querySelector('.faq-toggle');
  if (!list || !btn) return;
  btn.addEventListener('click', function () {
    var open = !list.classList.contains('all');
    list.classList.toggle('all', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = btn.getAttribute(open ? 'data-label-close' : 'data-label-open');
    if (!open) document.getElementById('faq').scrollIntoView({ block: 'start' });
  });
  if (location.hash && list.querySelector(location.hash + '.faq-extra')) btn.click();
})();

// Fenster: Bilder erst laden, wenn das Fenster in die Nähe kommt (die festen Bilder zählen sonst sofort als sichtbar)
(function () {
  var wins = document.querySelectorAll('.window');
  if (!wins.length) return;
  function load(w) {
    w.querySelectorAll('[data-srcset]').forEach(function (el) { el.srcset = el.getAttribute('data-srcset'); el.removeAttribute('data-srcset'); });
  }
  if (!('IntersectionObserver' in window)) { wins.forEach(load); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { load(e.target); io.unobserve(e.target); } });
  }, { rootMargin: '900px 0px' });
  wins.forEach(function (w) { io.observe(w); });
})();

// Abschlussbild: Höhe von Kontakt bis Seitenende, Bild erst kurz vorher laden
(function () {
  var c = document.querySelector('.finale'); if (!c) return;
  function size() {
    var top = c.getBoundingClientRect().top + window.scrollY, h = Math.ceil(document.documentElement.scrollHeight - top);
    document.body.style.setProperty('--fin-h', h + 'px');
    // Handy: Bild nach rechts schieben, damit die Sonne (33 % der Bildbreite) rechts vom Fusszeilen-Logo sichtbar ist
    if (window.innerWidth <= 760) {
      var vw = document.documentElement.clientWidth, imgW = Math.max(vw, h * 800 / 1291);
      document.body.style.setProperty('--sun-x', Math.round(vw * 0.5 - imgW * 0.331) + 'px');
    }
  }
  size(); window.addEventListener('resize', size); window.addEventListener('load', size);
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(document.body);
  if (!('IntersectionObserver' in window)) { document.body.classList.add('fin-on'); return; }
  var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { document.body.classList.add('fin-on'); io.disconnect(); } }, { rootMargin: '1200px 0px' });
  io.observe(c);
})();

// Computer: das grosse Logo im Foto fliegt beim Scrollen in die Leiste oben links (7.12., Idee Daniel).
// Eine fixe Kopie wird nur mit transform/opacity bewegt (kein Springen, kaum Rechenarbeit).
// Fertig, sobald unter der Leiste nur noch „Bed & Breakfast …“ zu sehen ist; dann steht das kleine Logo in der Leiste.
(function () {
  var hero = document.querySelector('.logo-hero'), brand = document.querySelector('.site-header .brand'),
      small = brand && brand.querySelector('.logo-small'), sub = document.querySelector('.hero-sub'),
      header = document.querySelector('.site-header');
  if (!hero || !small || !sub || !header) return;
  var desk = window.matchMedia('(min-width: 761px)'), calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var fly = hero.cloneNode(false); fly.className = 'logo-gold logo-hero logo-fly'; fly.setAttribute('aria-hidden', 'true');
  document.body.appendChild(fly);
  var g = null, busy = false;
  function reset() { fly.style.display = 'none'; hero.style.opacity = ''; brand.style.opacity = ''; }
  function measure() {
    var r = hero.getBoundingClientRect(), sr = sub.getBoundingClientRect(), y = window.scrollY;
    g = { x0: r.left, y0: r.top + y, w0: r.width, end: Math.max(60, sr.top + y - header.offsetHeight - 6) };
    fly.style.width = r.width + 'px';
  }
  function frame() {
    busy = false;
    if (!desk.matches || calm.matches) { reset(); return; }
    if (!g) measure();
    var y = window.scrollY, p = Math.min(1, Math.max(0, y / g.end));
    if (p <= 0) { reset(); brand.style.opacity = '0'; return; }
    if (p >= 1) { fly.style.display = 'none'; hero.style.opacity = '0'; brand.style.opacity = '1'; return; }
    // Bogen: zuerst nach links, dann hinauf in die Leiste, so fliegt es nicht quer über das Menü
    var s = small.getBoundingClientRect(), ex = 1 - Math.pow(1 - p, 3), ey = p * p, es = p * (2 - p);
    var ny = g.y0 - y, tx = g.x0 + ex * (s.left - g.x0), ty = ny + ey * (s.top - ny), sc = 1 + es * (s.width / g.w0 - 1);
    hero.style.opacity = '0';
    fly.style.display = 'block';
    fly.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + sc.toFixed(4) + ')';
    var f = p < .75 ? 0 : (p - .75) / .25;                                 // am Ende überblenden ins kleine Logo
    fly.style.opacity = (1 - f).toFixed(3); brand.style.opacity = f.toFixed(3);
  }
  function req() { if (!busy) { busy = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', req, { passive: true });
  window.addEventListener('resize', function () { g = null; reset(); req(); });
  window.addEventListener('load', function () { g = null; req(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { g = null; req(); });
  req();
})();

// Handy: Sprachwahl als eigener Knopf oben in der Leiste neben Hell/Dunkel (7.12.)
(function () {
  var lang = document.querySelector('.nav-lang'), nav = document.getElementById('main-nav'),
      actions = document.querySelector('.header-actions'), theme = document.querySelector('.theme-toggle');
  if (!lang || !nav || !actions || !theme) return;
  var mob = window.matchMedia('(max-width: 760px)');
  function place() {
    if (mob.matches) { if (lang.parentNode !== actions) actions.insertBefore(lang, theme); }
    else if (lang.parentNode !== nav) nav.appendChild(lang);
    lang.open = false;
  }
  place();
  if (mob.addEventListener) mob.addEventListener('change', place); else mob.addListener(place);
})();

/* Zeitlich begrenzte Hinweise (z. B. Weihnachtsaktion Gutscheine) nach Ablauf ausblenden */
(function () {
  var now = new Date();
  document.querySelectorAll('[data-until]').forEach(function (el) {
    var until = new Date(el.getAttribute('data-until') + 'T00:00:00');
    if (!isNaN(until) && now >= until) el.hidden = true;
  });
})();
