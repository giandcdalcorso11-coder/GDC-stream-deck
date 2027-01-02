(function () {
  'use strict'; // ES5 di proposito: deve girare su Safari 12 (iOS 12)

  var token = (/[?&]t=([^&]+)/.exec(location.search) || [])[1] || '';
  var PREVIEW = /[?&]preview=1/.test(location.search), pendingPreview = null;   // anteprima dentro l'editor dei pulsanti
  var THEMES = ['windows', 'apple', 'neon', 'dj'];
  var KIND = { windows: 'slider', apple: 'knob', neon: 'knob', dj: 'fader' };
  var PAL = { windows: { acc: '#0078d4', dng: '#e5484d' }, apple: { acc: '#ffffff', dng: '#ff9c9c' }, neon: { acc: '#00f0ff', dng: '#ff3b6b' }, dj: { acc: '#ff9d00', dng: '#ff3b30' } };
  var stage = document.getElementById('stage');

  var cfg = null, cfgVersion = null, fails = 0;
  var theme = 'windows', page = 'default', autoProfile = null, orient = 'land';
  var vols = {}, ctls = {}, lockUntil = {}, lastSend = {}, sendT = {}, lastState = null;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) { e.className = cls; } if (html) { e.innerHTML = html; } return e; }
  function ic(n) { return '<svg class="i"><use href="#ic-' + n + '" xlink:href="#ic-' + n + '"></use></svg>'; }
  function clamp(v) { return Math.max(0, Math.min(100, v)); }
  function now() { return new Date().getTime(); }
  function pad(n) { return n < 10 ? '0' + n : '' + n; }
  // etichette dal file di configurazione: solo testo, con <br> per andare a capo
  function setText(node, text) {
    var parts = String(text || '').split('<br>'), i;
    node.innerHTML = '';
    for (i = 0; i < parts.length; i++) {
      if (i) { node.appendChild(document.createElement('br')); }
      node.appendChild(document.createTextNode(parts[i]));
    }
  }
  function modeOf() { return orient === 'land' && page === 'default' ? 'idle' : 'app'; }

  /* ---- rete ---- */
  function api(method, path, body, cb) {
    var x = new XMLHttpRequest(), done = false;
    var url = path + (token ? (path.indexOf('?') > -1 ? '&' : '?') + 't=' + encodeURIComponent(token) : '');
    function end(err, data) { if (!done) { done = true; if (cb) { cb(err, data); } } }
    x.open(method, url, true);
    x.timeout = 4000;
    x.onload = function () {
      var d = null;
      try { d = JSON.parse(x.responseText); } catch (e) {}
      end(x.status >= 200 && x.status < 300 ? null : (d && d.error) || 'errore ' + x.status, d);
    };
    x.onerror = x.ontimeout = function () { end('rete'); };
    if (body) { x.setRequestHeader('Content-Type', 'application/json'); x.send(JSON.stringify(body)); }
    else { x.send(); }
  }

  /* ---- scala: lo "stage" e' 1024x768 (o 768x1024) e viene adattato alla finestra ---- */
  // iOS: window.orientation e' affidabile subito; innerWidth/innerHeight dopo una rotazione possono essere
  // ancora quelli vecchi (scambiati) o arrivare in ritardo: si corregge e si ricalcola piu' volte.
  function currentOrient() {
    if (typeof window.orientation === 'number') { return Math.abs(window.orientation) === 90 ? 'land' : 'port'; }
    return window.innerHeight > window.innerWidth ? 'port' : 'land';
  }
  function fit() {
    var w = window.innerWidth, h = window.innerHeight, o = currentOrient(), t0;
    if ((o === 'land' && h > w) || (o === 'port' && w > h)) { t0 = w; w = h; h = t0; }
    var sw = o === 'port' ? 768 : 1024, sh = o === 'port' ? 1024 : 768, k = Math.min(w / sw, h / sh);
    var t = 'scale(' + k + ')';
    stage.style.webkitTransform = t; stage.style.transform = t;
    stage.style.left = Math.max(0, (w - sw * k) / 2) + 'px';
    stage.style.top = Math.max(0, (h - sh * k) / 2) + 'px';
  }

  /* ---- trascinamento: tocco e mouse ---- */
  function drag(node, onStart, onMove, onEnd) {
    var active = false;
    function pos(e) { var t = e.touches && e.touches.length ? e.touches[0] : e; return { x: t.clientX, y: t.clientY }; }
    function down(e) { active = true; e.preventDefault(); onStart(pos(e)); }
    function move(e) { if (active) { e.preventDefault(); onMove(pos(e)); } }
    function up() { if (active) { active = false; if (onEnd) { onEnd(); } } }
    node.addEventListener('touchstart', down, false);
    node.addEventListener('touchmove', move, false);
    node.addEventListener('touchend', up, false);
    node.addEventListener('touchcancel', up, false);
    node.addEventListener('mousedown', function (e) {
      down(e);
      var mm = function (e2) { move(e2); };
      var mu = function () { document.removeEventListener('mousemove', mm); document.removeEventListener('mouseup', mu); up(); };
      document.addEventListener('mousemove', mm); document.addEventListener('mouseup', mu);
    });
  }

  /* ---- tocco su pulsante: scatta al rilascio anche se il dito si e' mosso un po' (iOS scarta il "click" se il dito scivola) ---- */
  var lastTap = 0;
  function tap(node, fn) {
    var sx = 0, sy = 0, st = 0, on = false;
    node.addEventListener('touchstart', function (e) {
      var t = e.touches[0]; sx = t.clientX; sy = t.clientY; st = now(); on = true;
      node.className += ' pressed';
    }, false);
    function off() { node.className = node.className.replace(/ pressed/g, ''); }
    node.addEventListener('touchmove', function (e) {
      var t = e.touches[0];
      if (on && Math.abs(t.clientX - sx) + Math.abs(t.clientY - sy) > 60) { on = false; off(); }   // e' uno scorrimento, non un tocco
    }, false);
    node.addEventListener('touchend', function (e) {
      off();
      if (!on) { return; }
      on = false;
      if (now() - st < 1500) { e.preventDefault(); lastTap = now(); fn(e); }
    }, false);
    node.addEventListener('touchcancel', function () { on = false; off(); }, false);
    node.addEventListener('click', function (e) { if (now() - lastTap > 700) { fn(e); } }, false);   // mouse; col tocco ci ha gia' pensato touchend
  }

  /* ---- quadranti disegnati (non usabili): limiti, contesto, CPU/RAM ---- */
  function arcPath(c, R, v) {
    var a1 = 135 + 270 * v, r0 = 135 * Math.PI / 180, r1 = a1 * Math.PI / 180;
    return 'M' + (c + R * Math.cos(r0)) + ' ' + (c + R * Math.sin(r0)) + ' A' + R + ' ' + R + ' 0 ' + ((a1 - 135) > 180 ? 1 : 0) + ' 1 ' + (c + R * Math.cos(r1)) + ' ' + (c + R * Math.sin(r1));
  }
  function dial(pct, D, sw, col, txt, fs, label) {
    var c = D / 2, R = c - sw / 2 - 1;
    var t = label
      ? '<text x="' + c + '" y="' + (c - 1) + '" text-anchor="middle" font-size="9" fill="currentColor" opacity=".7" style="font-family:inherit">' + label + '</text><text x="' + c + '" y="' + (c + 12) + '" text-anchor="middle" font-size="' + fs + '" font-weight="700" fill="currentColor" style="font-family:inherit">' + txt + '</text>'
      : '<text x="' + c + '" y="' + (c + fs * 0.35) + '" text-anchor="middle" font-size="' + fs + '" font-weight="700" fill="currentColor" style="font-family:inherit">' + txt + '</text>';
    return '<svg width="' + D + '" height="' + D + '" viewBox="0 0 ' + D + ' ' + D + '"><path d="' + arcPath(c, R, 1) + '" fill="none" stroke="rgba(128,128,128,.3)" stroke-width="' + sw + '" stroke-linecap="round"/>' +
      '<path d="' + arcPath(c, R, Math.max(pct / 100, 0.004)) + '" fill="none" stroke="' + col + '" stroke-width="' + sw + '" stroke-linecap="round"/>' + t + '</svg>';
  }

  /* ---- volume ---- */
  function postVol(id) { api('POST', '/api/volume', { target: id, value: Math.round(vols[id] || 0) }); }
  function sendVol(id) {
    var t = now(); lockUntil[id] = t + 1500;
    if (t - (lastSend[id] || 0) > 80) { lastSend[id] = t; postVol(id); }
    else { clearTimeout(sendT[id]); sendT[id] = setTimeout(function () { lastSend[id] = now(); postVol(id); }, 80); }
  }
  // tutti i valori sono possibili, ma vicino a un multiplo di 5 il valore si 'aggancia' (un aiuto per fermarsi sui 5)
  function detent(v) { var r = Math.round(v / 5) * 5; return Math.abs(v - r) <= 1.2 ? r : Math.round(v); }
  function setVol(id, v) { vols[id] = clamp(detent(v)); sendVol(id); if (ctls[id]) { ctls[id].draw(); } }

  function control(id, name, size) {
    var kind = KIND[theme], box = el('div', 'ctl'), label = el('div', 'lbl'), obj = { draw: null };
    var L = orient === 'land', I = modeOf() === 'idle', big = size === 'lg', i;
    function drawLabel() {
      var v = vols[id];
      label.innerHTML = '';
      var s = el('span'); s.appendChild(document.createTextNode(name)); label.appendChild(s);
      label.appendChild(el('b', '', v == null ? '&mdash;' : Math.round(v) + '%'));
      box.className = 'ctl' + (v == null ? ' off' : '');
    }
    function val() { return vols[id] == null ? 0 : vols[id]; }

    if (kind === 'fader') {
      var H = big ? (I ? 150 : 130) : (I ? 120 : (L ? 90 : 104)), CH = big ? 28 : 22;
      var fd = el('div', 'fd ' + size, '<div class="scale"></div><div class="slot"></div><div class="cap"></div>');
      fd.style.height = H + 'px';
      var cap = fd.querySelector('.cap'), vu = null;
      obj.draw = function () {
        cap.style.top = (8 + (100 - val()) / 100 * (H - 16) - CH / 2) + 'px'; drawLabel();
        if (vu) { var n = Math.round(val() / 100 * 12), k; for (k = 0; k < 12; k++) { vu.childNodes[k].className = (k < n ? 'on ' : '') + (k < 7 ? 'g' : k < 10 ? 'o' : 'r'); } }
      };
      var mvF = function (p) { var r = fd.getBoundingClientRect(), k = r.height / H; setVol(id, 100 - (p.y - r.top - 8 * k) / ((H - 16) * k) * 100); };
      var row = el('div', 'fdrow'); row.appendChild(fd);
      drag(row, mvF, mvF, function () { postVol(id); });
      if (big) { vu = el('div', 'vu'); vu.style.height = H + 'px'; for (i = 0; i < 12; i++) { vu.appendChild(el('i')); } row.appendChild(vu); }
      box.appendChild(row); box.appendChild(label);
    } else if (kind === 'slider') {
      var s = el('div', 'sl ' + size, '<div class="tk"></div><div class="fl"></div><div class="th"></div>');
      var fl = s.querySelector('.fl'), th = s.querySelector('.th');
      obj.draw = function () { fl.style.width = val() + '%'; th.style.left = val() + '%'; drawLabel(); };
      var mvS = function (p) { var r = s.getBoundingClientRect(); setVol(id, (p.x - r.left) / r.width * 100); };
      drag(s, mvS, mvS, function () { postVol(id); });
      box.appendChild(s); box.appendChild(label);
    } else {
      // manopola: si gira con un gesto circolare attorno al centro (orario = piu' volume)
      var D = big ? (L ? (I ? 196 : 164) : 140) : (L ? (I ? 104 : 58) : 92), R = D / 2 - (big ? 12 : 8), sw = big ? 11 : 8, c = D / 2, ap = theme === 'apple', nn = theme === 'neon';
      var NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('viewBox', '0 0 ' + D + ' ' + D); svg.setAttribute('width', D); svg.setAttribute('height', D); svg.setAttribute('class', 'kn');
      var pt = function (a, r) { a = a * Math.PI / 180; return [c + r * Math.cos(a), c + r * Math.sin(a)]; };
      var gloss = function (r) { var p0 = pt(200, r - 3), p1 = pt(290, r - 3); return 'M' + p0[0] + ' ' + p0[1] + ' A' + (r - 3) + ' ' + (r - 3) + ' 0 0 1 ' + p1[0] + ' ' + p1[1]; };
      obj.draw = function () {
        var v = val() / 100, ri = R - sw - 4, a = pt(135 + 270 * v, ri - 3), b = pt(135 + 270 * v, ri - (big ? 24 : 14));
        svg.innerHTML =
          '<path d="' + arcPath(c, R, 1) + '" fill="none" stroke="' + (ap ? 'rgba(255,255,255,.22)' : '#1a1a44') + '" stroke-width="' + sw + '" stroke-linecap="round"/>' +
          '<path d="' + arcPath(c, R, Math.max(v, 0.002)) + '" fill="none" stroke="' + (ap ? '#fff' : '#00f0ff') + '" stroke-width="' + sw + '" stroke-linecap="round"' + (nn ? ' style="filter:drop-shadow(0 0 6px #00f0ff)"' : '') + '/>' +
          '<circle cx="' + c + '" cy="' + c + '" r="' + ri + '" fill="' + (ap ? 'rgba(255,255,255,.16)' : '#0d0d2b') + '" ' + (nn ? 'stroke="#00f0ff" stroke-opacity=".5"' : ap ? 'stroke="rgba(255,255,255,.6)" stroke-width="1.5"' : '') + '/>' +
          (ap ? '<path d="' + gloss(ri) + '" fill="none" stroke="rgba(255,255,255,.75)" stroke-width="2" stroke-linecap="round"/>' : '') +
          '<line x1="' + b[0] + '" y1="' + b[1] + '" x2="' + a[0] + '" y2="' + a[1] + '" stroke="' + (ap ? '#fff' : '#00f0ff') + '" stroke-width="' + (big ? 5 : 3) + '" stroke-linecap="round"/>' +
          (big ? '<text x="' + c + '" y="' + (c + 9) + '" font-size="28">' + (vols[id] == null ? '--' : Math.round(val())) + '</text>' : '');
        drawLabel();
      };
      var prev = null, acc = 0;
      var ang = function (p) { var r = svg.getBoundingClientRect(), dx = p.x - (r.left + r.width / 2), dy = p.y - (r.top + r.height / 2); return { a: Math.atan2(dy, dx) * 180 / Math.PI, d: Math.sqrt(dx * dx + dy * dy) / r.width * D }; };
      drag(box, function (p) { prev = ang(p); acc = val(); }, function (p) {
        var cur = ang(p);
        if (cur.d < 10 || prev.d < 10) { prev = cur; return; }
        var d = cur.a - prev.a; if (d > 180) { d -= 360; } if (d < -180) { d += 360; }
        prev = cur; acc = clamp(acc + d / 270 * 100); setVol(id, acc);
      }, function () { postVol(id); });
      box.appendChild(svg); box.appendChild(label);
    }
    obj.el = box; ctls[id] = obj; obj.draw();
    return box;
  }

  /* ---- luminosita' ---- */
  var dimLevel = 0, DIMS = [0, 0.4, 0.7];
  try { dimLevel = parseInt(localStorage.getItem('dim'), 10) || 0; } catch (e) {}
  function applyDim() { $('dim').style.opacity = DIMS[dimLevel]; }

  /* ---- selettori a riposo: stile (4) e luminosita' (3), con il rettangolo evidenziato che scivola ---- */
  var THEME_NAMES = { windows: 'Windows', apple: 'Glass', neon: 'Neon', dj: 'DJ' }, selFrom = {};
  function selRow(cls, items, cur, from) {
    var row = el('div', 'sel ' + cls), hi = el('i', 'selhi'), n = items.length;
    hi.style.width = (100 / n) + '%';
    hi.style.left = ((from == null ? cur : from) * 100 / n) + '%';
    row.appendChild(hi);
    items.forEach(function (it, k) { row.appendChild(el('span', 'seli' + (k === cur ? ' on' : ''), it.html)); });
    if (from != null && from !== cur) { setTimeout(function () { hi.style.left = (cur * 100 / n) + '%'; }, 40); }
    return row;
  }
  var DIM_ORDER = [2, 1, 0];     // da sinistra a destra: poca luce -> piena luce
  function dimIcon(l) {
    var f = l === 0 ? '<circle cx="12" cy="12" r="6" fill="currentColor"/>' : l === 1 ? '<path d="M12 6a6 6 0 0 1 0 12z" fill="currentColor"/><circle cx="12" cy="12" r="6"/>' : '<circle cx="12" cy="12" r="6"/>';
    return '<svg class="i" viewBox="0 0 24 24" style="fill:none">' + f + '</svg>';
  }
  function styleSel() {
    var items = THEMES.map(function (t) { return { html: THEME_NAMES[t] }; });
    var cur = THEMES.indexOf(theme), from = selFrom.theme; selFrom.theme = null;
    var w = el('div', 'selw'); w.appendChild(el('span', 'sell', 'Stile'));
    w.appendChild(selRow('selstyle', items, cur, from));
    return w;
  }
  function dimSel() {
    var items = DIM_ORDER.map(function (l) { return { html: dimIcon(l) }; });
    var w = el('div', 'selw'); w.appendChild(el('span', 'sell', 'Luminosit&agrave;'));
    w.appendChild(selRow('seldim', items, DIM_ORDER.indexOf(dimLevel), null));
    return w;
  }
  function moveDimSel() {
    var k = DIM_ORDER.indexOf(dimLevel), hi = document.querySelector('.seldim .selhi'), it = document.querySelectorAll('.seldim .seli'), j;
    if (hi) { hi.style.left = (k * 100 / DIM_ORDER.length) + '%'; }
    for (j = 0; j < it.length; j++) { it[j].className = 'seli' + (j === k ? ' on' : ''); }
  }

  /* ---- pulsanti ---- */
  function keyButton(b, extra) {
    var k = el('button', 'key' + (extra || '') + (b.small ? ' sm' : ''), ic(b.icon));
    var s = el('span'); setText(s, b.label); k.appendChild(s);
    k.setAttribute('data-c', b.cat || 'sys');
    tap(k, function () {
      api('POST', '/api/press', { id: b.id }, function (err) {
        if (err) { k.className += ' err'; setTimeout(function () { k.className = k.className.replace(' err', ''); }, 600); }
      });
    });
    return k;
  }

  /* ---- pagina con trackpad (Bambu Studio): due trackpad (tasto sinistro / destro del mouse) e la rotella dello zoom ---- */
  var padQ = [], padBusy = false, padSpeed = 2, padOn = false;
  function padPump() {
    if (padBusy || !padQ.length) { return; }
    var m = padQ.shift();
    while (m.phase === 'move' && padQ.length && padQ[0].phase === 'move' && padQ[0].pad === m.pad) { var n = padQ.shift(); m.dx += n.dx; m.dy += n.dy; }
    padBusy = true;
    api('POST', m.wheel ? '/api/wheel' : '/api/pad', m.wheel ? { delta: m.delta } : m, function () { padBusy = false; padPump(); });
  }
  function padSend(m) { padQ.push(m); padPump(); }
  function mkPad(which, title, sub) {
    var d = el('div', 'pad'), dot = el('i', 'pdot'), hint = el('div', 'phint');
    hint.appendChild(el('b', '', title)); hint.appendChild(el('span', '', sub));
    d.appendChild(hint); d.appendChild(dot);
    var last = null, ax = 0, ay = 0, timer = null, idle = 0;
    function flush() {
      if (ax || ay) { padSend({ phase: 'move', pad: which, dx: Math.round(ax), dy: Math.round(ay) }); ax = ay = 0; idle = 0; }
      else if (++idle > 15) { padSend({ phase: 'move', pad: which, dx: 0, dy: 0 }); idle = 0; }   // segnale di vita
    }
    function rel(p) { var r = d.getBoundingClientRect(), k = r.width / (d.offsetWidth || r.width); return { x: (p.x - r.left) / k, y: (p.y - r.top) / k }; }
    drag(d, function (p) {
      if (padOn) { return; }
      padOn = true; last = p; ax = ay = 0; idle = 0;
      var q = rel(p); dot.style.left = q.x + 'px'; dot.style.top = q.y + 'px'; d.className = 'pad on';
      padSend({ phase: 'down', pad: which });
      timer = setInterval(flush, 30);
    }, function (p) {
      if (!padOn || !last) { return; }
      ax += (p.x - last.x) * padSpeed; ay += (p.y - last.y) * padSpeed; last = p;
      var q = rel(p); dot.style.left = q.x + 'px'; dot.style.top = q.y + 'px';
    }, function () {
      if (!padOn || !timer) { return; }
      clearInterval(timer); timer = null; flush();
      padSend({ phase: 'up', pad: which }); padOn = false; d.className = 'pad';
    });
    return d;
  }
  function mkWheel() {
    var w = el('div', 'pwheel'), lab = el('div', 'phint');
    lab.appendChild(el('b', '', 'Zoom')); lab.appendChild(el('span', '', 'scorri a destra per avvicinare, a sinistra per allontanare'));
    w.appendChild(lab);
    var last = null, acc = 0, off = 0, vel = 0, timer = null, mom = null;
    function flush() {
      var d = Math.round(acc); acc -= d;
      if (d) { padSend({ wheel: true, delta: d }); }
    }
    function spin(dx) { acc += dx * 5; off += dx; w.style.backgroundPosition = (off % 20) + 'px 0'; }
    drag(w, function (p) { last = p; vel = 0; clearInterval(mom); clearInterval(timer); timer = setInterval(flush, 40); }, function (p) {
      var dx = p.x - last.x; last = p; vel = dx; spin(dx);
    }, function () {
      clearInterval(timer);
      clearInterval(mom);
      mom = setInterval(function () {            // la ruota continua un po' e rallenta
        vel *= 0.92; if (Math.abs(vel) < 0.6) { clearInterval(mom); flush(); return; }
        spin(vel); flush();
      }, 40);
    });
    return w;
  }
  // piccola freccia in alto a destra di un pulsante: apre una tendina con altri pulsanti
  var openMenu = null;
  function closeMenu() { if (openMenu) { openMenu.parentNode && openMenu.parentNode.removeChild(openMenu); openMenu = null; } }
  document.addEventListener('touchstart', function (e) { if (openMenu && !openMenu.contains(e.target) && !(e.target.closest && e.target.closest('.pvarrow'))) { closeMenu(); } }, false);
  document.addEventListener('mousedown', function (e) { if (openMenu && !openMenu.contains(e.target) && !(e.target.closest && e.target.closest('.pvarrow'))) { closeMenu(); } }, false);
  function menuArrow(wrap, items) {
    var a = el('button', 'pvarrow', ic('chev'));
    tap(a, function () {
      if (openMenu) { closeMenu(); return; }
      var m = el('div', 'pvmenu');
      items.forEach(function (b) {
        var k = keyButton(b, ' mi');
        k.addEventListener('touchend', function () { setTimeout(closeMenu, 60); }, false);
        k.addEventListener('click', function () { setTimeout(closeMenu, 60); }, false);
        m.appendChild(k);
      });
      wrap.appendChild(m); openMenu = m;
    });
    return a;
  }
  // pagina con una griglia 3 x 3 di pulsanti tutti uguali (l'ultimo posto della prima riga puo' avere una tendina)
  function gridShell(page) {
    var g = el('div', 'pvg3');
    page.buttons.forEach(function (b) {
      var w = el('div', 'pvb'); w.appendChild(keyButton(b, ''));
      if (b.menu && b.menu.length) { w.appendChild(menuArrow(w, b.menu)); }
      g.appendChild(w);
    });
    return g;
  }
  // pagina con due pulsanti grandi in alto (pos tl / tr) e, sotto, una griglia di pulsanti
  function topGridShell(page) {
    var pv = el('div', 'pv'), top = el('div', 'pvt'), l = el('div', 'pvs'), r = el('div', 'pvs'), grid = el('div', 'pvg');
    page.buttons.forEach(function (b) {
      var k = keyButton(b, '');
      if (b.pos) {
        var w = el('div', 'pvb'); w.appendChild(k);
        if (b.menu && b.menu.length) { w.appendChild(menuArrow(w, b.menu)); }
        (b.pos === 'tr' ? r : l).appendChild(w);
      } else {
        if ((b.span || 1) > 1) { k.style.gridColumn = 'span ' + b.span; }
        grid.appendChild(k);
      }
    });
    top.appendChild(l); top.appendChild(r); pv.appendChild(top); pv.appendChild(grid);
    return pv;
  }
  /* ---- ghiere infinite (DaVinci Resolve): ogni scatto di rotazione manda un tasto al computer ---- */
  var jogBusy = false;
  function jogSend(body) {
    jogBusy = true;
    api('POST', '/api/keys', body, function () { jogBusy = false; });
  }
  function jogDial(d) {
    var box = el('div', 'jog'), NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), D = 260, c = D / 2, i, ticks = '';
    for (i = 0; i < 36; i++) {
      var an = i * 10 * Math.PI / 180, big = i % 3 === 0, r0 = 118 - (big ? 14 : 8), r1 = 118;
      ticks += '<line x1="' + (c + r0 * Math.cos(an)) + '" y1="' + (c + r0 * Math.sin(an)) + '" x2="' + (c + r1 * Math.cos(an)) + '" y2="' + (c + r1 * Math.sin(an)) + '" stroke-width="' + (big ? 3 : 2) + '"/>';
    }
    svg.setAttribute('viewBox', '0 0 ' + D + ' ' + D); svg.setAttribute('class', 'jogsvg');
    svg.innerHTML = '<g class="jt" id="jt-' + d.id + '">' + ticks + '<circle class="jd" cx="' + c + '" cy="' + (c - 84) + '" r="9"/></g><circle class="jc" cx="' + c + '" cy="' + c + '" r="62"/>';
    var g = svg.querySelector('.jt'), lab = el('div', 'jl'), hint = el('div', 'jh', ''), rot = 0, prev = null, acc = 0, timer = null, dir = 0;
    lab.appendChild(document.createTextNode(d.label)); hint.appendChild(document.createTextNode(d.hint || ''));
    var face = el('div', 'jogface'); face.appendChild(svg); box.appendChild(face); box.appendChild(lab); box.appendChild(hint);
    function ang(p) { var r = face.getBoundingClientRect(); return { a: Math.atan2(p.y - (r.top + r.height / 2), p.x - (r.left + r.width / 2)) * 180 / Math.PI, d: Math.sqrt(Math.pow(p.x - (r.left + r.width / 2), 2) + Math.pow(p.y - (r.top + r.height / 2), 2)) / r.width }; }
    function flush() {
      var n = Math.floor(Math.abs(acc) / d.step);
      if (!n || jogBusy) { return; }
      var dir = acc > 0 ? d.cw : d.ccw;
      acc += acc > 0 ? -n * d.step : n * d.step;
      n = Math.min(n, 12);
      jogSend(d.mod ? { mod: d.mod, n: dir * n } : { key: dir, n: n });
    }
    drag(face, function (p) { prev = ang(p); acc = 0; box.className = 'jog on'; timer = setInterval(flush, 45); }, function (p) {
      var cur = ang(p);
      if (cur.d < 0.1 || prev.d < 0.1) { prev = cur; return; }
      var dl = cur.a - prev.a; if (dl > 180) { dl -= 360; } if (dl < -180) { dl += 360; }
      prev = cur; rot += dl; acc += dl;
      g.setAttribute('transform', 'rotate(' + rot.toFixed(1) + ' ' + c + ' ' + c + ')');
    }, function () { clearInterval(timer); timer = null; acc = 0; box.className = 'jog'; });
    return box;
  }
  // pagina con i pulsanti in alto e due ghiere sotto
  function dialsShell(page) {
    var pv = el('div', 'pv'), top = el('div', 'dvt'), row = el('div', 'dvd'), bot = el('div', 'dvt dvb');
    page.buttons.forEach(function (b) {
      var w = el('div', 'pvb'), f = b.flex || 1; w.appendChild(keyButton(b, ''));
      if (b.pos === 'bottom') { w.style.webkitFlex = f; w.style.flex = f; bot.appendChild(w); } else { top.appendChild(w); }
    });
    (page.dials || []).forEach(function (d) { row.appendChild(jogDial(d)); });
    pv.appendChild(top); pv.appendChild(row); pv.appendChild(bot);
    return pv;
  }
  function padsShell(page) {
    var pv = el('div', 'pv'), top = el('div', 'pvt'), mid = el('div', 'pvm');
    var l = el('div', 'pvs'), r = el('div', 'pvs'), i;
    page.buttons.forEach(function (b) {
      var w = el('div', 'pvb'), k = keyButton(b, '');
      w.appendChild(k);
      if (b.menu && b.menu.length) { w.appendChild(menuArrow(w, b.menu)); }
      (b.pos === 'tr' ? r : l).appendChild(w);
    });
    top.appendChild(l); top.appendChild(r);
    mid.appendChild(mkPad('left', 'Sposta il modello', 'tasto sinistro del mouse'));
    mid.appendChild(mkPad('right', 'Muoviti nello spazio', 'tasto destro del mouse'));
    pv.appendChild(top); pv.appendChild(mid); pv.appendChild(mkWheel());
    return pv;
  }

  /* ---- pagina Claude: limiti e sessioni (dati dall'estensione di Edge) ---- */
  var KIND_LABEL = { chat: 'Chat', code: 'Claude Code', project: 'Progetto', projects: 'Progetti', design: 'Design', artifacts: 'Artefatti', cowork: 'Cowork', customize: 'Personalizza' };
  var cvSig = '', DAYS_SHORT = ['dom', 'lun', 'mar', 'mer', 'gio', 'ven', 'sab'];
  function hhmm(d) { return pad(d.getHours()) + ':' + pad(d.getMinutes()); }
  function resetText(l, weekly) {
    if (!l) { return ''; }
    var d = l.resetsAt ? new Date(l.resetsAt) : null;
    if (!d || isNaN(d.getTime())) { return l.label ? 'si azzera ' + l.label : ''; }
    if (weekly) { return 'si azzera ' + DAYS_SHORT[d.getDay()] + ' ' + hhmm(d); }
    var mins = Math.max(0, Math.round((d.getTime() - now()) / 60000));
    return 'si azzera alle ' + hhmm(d) + ' (tra ' + (mins >= 60 ? Math.floor(mins / 60) + ' h ' : '') + (mins % 60) + ' min)';
  }
  function limitDial(title, l, weekly) {
    var pal = PAL[theme], d = el('div', 'dl');
    var col = l && l.pct >= 85 ? pal.dng : pal.acc;
    d.innerHTML = dial(l ? l.pct : 0, 60, 6, col, l ? Math.round(l.pct) + '%' : '--', 15);
    var t = el('div'), tt = el('div', 'tt'), sm = el('small');
    tt.appendChild(document.createTextNode(title)); sm.appendChild(document.createTextNode(l ? resetText(l, weekly) : 'non disponibile'));
    t.appendChild(tt); t.appendChild(sm); d.appendChild(t);
    return d;
  }
  function stIcon(st) {
    return '<span class="st ' + st + '">' + (st === 'working' ? '<i></i><i></i><i></i>' : st === 'done' ? ic('chk') : st === 'needs' ? '?' : '') + '</span>';
  }
  // scorrimento col dito della lista (fatto a mano: sull'iPad lo scorrimento nativo dentro la pagina ridimensionata non e' affidabile)
  var scrolledAt = 0;
  function attachScroll(box) {
    var y0 = 0, top0 = 0, v = 0, ly = 0, lt = 0, moving = false, timer = null, k = 1;
    box.addEventListener('touchstart', function (e) {
      clearInterval(timer); y0 = e.touches[0].clientY; top0 = box.scrollTop; ly = y0; lt = now(); v = 0; moving = false; k = stageK();
    }, false);
    box.addEventListener('touchmove', function (e) {
      var y = e.touches[0].clientY, dy = (y - y0) / k, t = now();
      if (!moving && Math.abs(dy) < 6) { return; }
      moving = true; scrolledAt = t; e.preventDefault();
      box.scrollTop = top0 - dy;
      if (t > lt) { v = 0.6 * v + 0.4 * ((ly - y) / k / (t - lt)); }
      ly = y; lt = t;
    }, false);
    box.addEventListener('touchend', function () {
      if (!moving) { return; }
      scrolledAt = now();
      var vel = v * 16;
      if (now() - lt > 120) { return; }                  // il dito si era fermato: niente inerzia
      timer = setInterval(function () { box.scrollTop += vel; vel *= 0.95; if (Math.abs(vel) < 0.3) { clearInterval(timer); } }, 16);
    }, false);
    box.addEventListener('touchcancel', function () { moving = false; }, false);
  }
  function claudeShell() {
    var cv = el('div', 'cv'), u = el('div', 'panel'), ss = el('div', 'panel cvs');
    u.id = 'cvu'; ss.id = 'cvs';
    u.appendChild(el('h4', '', 'Utilizzo')); u.appendChild(el('div', '', ''));
    ss.appendChild(el('h4', '', 'Sessioni aperte')); ss.appendChild(el('div', '', ''));
    attachScroll(ss);
    cv.appendChild(u); cv.appendChild(ss);
    cvSig = '';
    return cv;
  }
  function renderClaude(cl) {
    var u = $('cvu'), ss = $('cvs');
    if (!u || !ss || !cl) { return; }
    var offline = cl.age === null || cl.age > 25;
    var sig = JSON.stringify([cl.tabs, cl.usage, offline]) + Math.floor(now() / 60000);
    if (sig === cvSig) { return; }
    cvSig = sig;
    var ub = u.childNodes[1], sb = ss.childNodes[1], pal = PAL[theme];
    ub.innerHTML = ''; sb.innerHTML = '';
    if (offline) {
      ub.appendChild(el('div', 'cvmsg', 'Estensione di Edge non collegata'));
      sb.appendChild(el('div', 'cvmsg', 'Apri Edge con l’estensione installata (vedi edge-extension/LEGGIMI.txt).'));
      return;
    }
    if (cl.usage && (cl.usage.fiveHour || cl.usage.week)) {
      var row = el('div', 'cvl');
      row.appendChild(limitDial('Limite di 5 ore', cl.usage.fiveHour, false));
      row.appendChild(limitDial('Settimanale', cl.usage.week, true));
      ub.appendChild(row);
    } else {
      ub.appendChild(el('div', 'cvmsg', 'Limiti non disponibili' + (cl.usage && cl.usage.error ? ': ' + cl.usage.error : ' (in lettura...)')));
    }
    var groups = {}, order = [];
    (cl.tabs || []).forEach(function (t) {
      var kd = t.kind || 'code', lab = KIND_LABEL[kd] || (kd.charAt(0).toUpperCase() + kd.slice(1));
      var gt = kd === 'project' ? (t.projName || 'Progetto') : kd === 'code' ? (t.group || t.project || '') : lab;
      var k = kd + ':' + (gt || 'w' + t.windowId);
      if (!groups[k]) { groups[k] = { title: gt, tag: kd === 'project' ? 'Progetto · ' + (t.projName || '') : kd === 'code' ? 'Claude Code' : lab, tabs: [], desks: [] }; order.push(k); }
      groups[k].tabs.push(t);
      if (t.desktop && groups[k].desks.indexOf(t.desktop) < 0) { groups[k].desks.push(t.desktop); }
    });
    if (!order.length) { sb.appendChild(el('div', 'cvmsg', 'Nessuna sessione di Claude aperta in Edge')); return; }
    order.forEach(function (k, gi) {
      var g = groups[k], gh = el('div', 'gh'), gl = el('span', 'gl');
      gl.appendChild(document.createTextNode(g.title || 'Finestra ' + (gi + 1))); gh.appendChild(gl);
      var dk = el('span', 'gd');
      dk.appendChild(document.createTextNode(g.tag + (g.desks.length ? '  ·  Desktop ' + g.desks.sort().join(', ') : '')));
      gh.appendChild(dk);
      sb.appendChild(gh);
      g.tabs.forEach(function (t) {
        var r = el('div', 'sx' + (t.current ? ' on' : '')), nm = el('div', 'nm');
        nm.appendChild(document.createTextNode(t.name || (t.title && t.title !== 'Claude Code' ? t.title : (t.kind === 'code' ? 'Sessione' : (KIND_LABEL[t.kind] || 'Pagina')))));
        r.appendChild(nm);
        r.insertAdjacentHTML('beforeend', stIcon(t.status || 'idle'));
        if (t.context !== null && t.context !== undefined) {
          var cc = el('div', 'cx2');
          cc.innerHTML = dial(t.context, 46, 5, t.context >= 85 ? pal.dng : t.context >= 70 ? '#f5a623' : pal.acc, t.context, 13);
          r.appendChild(cc);
        }
        r.addEventListener('click', function () { if (now() - scrolledAt < 350) { return; } api('POST', '/api/claude/focus', { tabId: t.id, windowId: t.windowId }); });
        sb.appendChild(r);
      });
    });
  }

  /* ---- schede e pagina ---- */
  function pageById(id) { var i; for (i = 0; i < cfg.pages.length; i++) { if (cfg.pages[i].id === id) { return cfg.pages[i]; } } return null; }
  function markTabs() {
    var ts = document.querySelectorAll('#tabs .tab'), i;
    for (i = 0; i < ts.length; i++) { ts[i].className = 'tab' + (cfg.pages[i] && cfg.pages[i].id === page ? ' on' : ''); }
  }
  function buildPage(onlyDeck) {
    closeMenu();
    var tabs = $('tabs'), deck = $('deck');
    if (!tabs || !cfg) { return; }
    deck.innerHTML = '';
    var cur = pageById(page);
    if (!cur && cfg.pages.length) { cur = cfg.pages[0]; page = cur.id; }
    if (onlyDeck) { markTabs(); }
    else {
      tabs.innerHTML = '';
      cfg.pages.forEach(function (p) {
        var t = el('button', 'tab' + (p.id === page ? ' on' : ''), ic(p.icon || 'desk'));
        var l = el('span', 'tl'); l.appendChild(document.createTextNode(p.name)); t.appendChild(l);
        t.setAttribute('data-k', 't-' + p.id);
        tap(t, function () { goPage(p.id); });
        tabs.appendChild(t);
      });
    }
    if (cur && cur.view === 'grid3') {
      deck.appendChild(gridShell(cur));
    } else if (cur && cur.view === 'topgrid') {
      deck.appendChild(topGridShell(cur));
    } else if (cur && cur.view === 'dials') {
      deck.appendChild(dialsShell(cur));
    } else if (cur && cur.view === 'pads') {
      deck.appendChild(padsShell(cur));
    } else if (cur && cur.view === 'claude') {
      deck.appendChild(claudeShell());
      if (lastState) { renderClaude(lastState.claude); }
    } else if (cur) {
      cur.buttons.forEach(function (b) {
        var k = keyButton(b, ''), sp = b.span || 1;
        if (sp > 1) { k.style.gridColumn = 'span ' + sp; }
        deck.appendChild(k);
      });
    }
  }

  /* ---- costruzione dell'interfaccia ---- */
  function buildAll(opts) {
    if (!cfg) { return; }
    ctls = {};
    var mode = modeOf();
    stage.className = 't-' + theme + ' ' + orient + (orient === 'land' ? ' ' + mode : '');
    stage.innerHTML = '';
    var c1 = el('section', 'card', '<div id="clock">--:--<small>--</small></div><div id="date">&nbsp;</div>'); c1.id = 'c1'; c1.setAttribute('data-k', 'c1');
    var pal = PAL[theme], sd = orient === 'land' ? (mode === 'idle' ? 54 : 50) : 60;
    var sys = el('section', 'card', '<div id="cpuk">' + dial(0, sd, 5, pal.acc, '--', 13, 'CPU') + '</div><div id="ramk">' + dial(0, sd, 5, pal.acc, '--', 13, 'RAM') + '</div>'); sys.id = 'sys'; sys.setAttribute('data-k', 'sys');
    var c2 = el('section', 'card', '<div id="now"><div id="art">' + ic('note') + '</div><div id="meta"><div id="song">Spotify</div><div id="artist">&nbsp;</div></div></div>' +
      '<div id="tr"><button class="tb" data-cmd="prev">' + ic('prev') + '</button><button class="tb big" id="ppbtn" data-cmd="playpause">' + ic('pp') + '</button><button class="tb" data-cmd="next">' + ic('next') + '</button></div>'); c2.id = 'c2'; c2.setAttribute('data-k', 'c2');
    var vol = el('section', 'card'); vol.id = 'vol'; vol.setAttribute('data-k', 'vol');
    var m = el('div'); m.id = 'master'; m.appendChild(control('master', 'Volume PC', 'lg'));
    var a = el('div'); a.id = 'apps';
    fillApps(a);
    vol.appendChild(m); vol.appendChild(a);
    // comandi desktop: in orizzontale con un programma i grandi sono precedente/successivo (ordine "app"); a riposo e in verticale ordine del file
    var desk = el('section'); desk.id = 'deskrow';
    var list = cfg.desktop.slice(), appMode = orient === 'land' && mode === 'app';
    if (appMode) { list.sort(function (x, y) { return (x.appOrder || 0) - (y.appOrder || 0); }); }
    list.forEach(function (b) {
      var k = keyButton(b, ' dkb'); k.setAttribute('data-k', 'd-' + b.id);
      if (appMode) { k.style.gridColumn = 'span ' + (b.appSpan || 2); }
      else { var f = b.flex || 1; k.style.webkitFlex = f; k.style.flex = f; }
      desk.appendChild(k);
    });
    var strip = el('section', '', '<div id="tabs"></div>'); strip.id = 'strip';
    var deck = el('section'); deck.id = 'deck';
    var left = el('div'); left.id = 'leftcol'; var top2 = el('div'); top2.id = 'toprow';
    top2.appendChild(c1); top2.appendChild(sys);
    left.appendChild(top2); left.appendChild(c2); left.appendChild(vol); left.appendChild(desk);
    var right = el('div'); right.id = 'rightcol'; right.appendChild(strip); right.appendChild(deck);
    stage.appendChild(left); stage.appendChild(right);
    if (theme === 'dj') {
      var w = '<svg class="wave" viewBox="0 0 500 60" preserveAspectRatio="none">', x, q;
      for (x = 0; x < 500; x += 4) { q = 7 + Math.abs(Math.sin(x / 17) * Math.sin(x / 53)) * 22; w += '<rect x="' + x + '" y="' + (30 - q) + '" width="2" height="' + (q * 2) + '" fill="' + (x < 220 ? '#2f9bff' : '#1c4f8a') + '"/>'; }
      c2.insertAdjacentHTML('beforeend', w + '</svg>');
    }
    if (orient === 'land' && mode === 'idle') { c1.appendChild(styleSel()); sys.insertBefore(dimSel(), sys.firstChild); }
    // tocco sull'orologio: cambia stile; tocco su CPU/RAM: luminosita'
    tap(c1, function () {
      selFrom.theme = THEMES.indexOf(theme);
      theme = THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
      try { localStorage.setItem('theme', theme); } catch (e) {}
      buildAll(); tick();
    });
    tap(sys, function () {
      dimLevel = (dimLevel + 1) % DIMS.length; applyDim(); moveDimSel();
      try { localStorage.setItem('dim', dimLevel); } catch (e) {}
    });
    Array.prototype.forEach.call(c2.querySelectorAll('[data-cmd]'), function (b) {
      tap(b, function () { api('POST', '/api/media', { cmd: b.getAttribute('data-cmd') }); });
    });
    buildPage(); fit(); tick();
    if (lastState) { render(lastState); }
    Object.keys(ctls).forEach(function (k) { ctls[k].draw(); });
    if (opts && opts.morph) { flip(opts.morph); }
  }

  /* ---- transizioni: ogni elemento parte dalla posizione e dalla misura che aveva e scivola in quella nuova ---- */
  var T_MS = 480, T_EASE = 'cubic-bezier(.25,.8,.25,1)', CARDS = ['c1', 'sys', 'c2', 'vol'];
  function setTr(n, v) { n.style.webkitTransition = v; n.style.transition = v; }
  function setTf(n, v) { n.style.webkitTransform = v; n.style.transform = v; }
  function stageK() { return stage.offsetWidth ? stage.getBoundingClientRect().width / stage.offsetWidth : 1; }
  function snap() {
    var m = {}, nodes = stage.querySelectorAll('[data-k]'), i;
    for (i = 0; i < nodes.length; i++) { m[nodes[i].getAttribute('data-k')] = nodes[i].getBoundingClientRect(); }
    return m;
  }
  function flip(before) {
    var k = stageK(), nodes = stage.querySelectorAll('[data-k]'), moved = [], fades = [], i, j, n, key, o, r, kids;
    for (i = 0; i < nodes.length; i++) {
      n = nodes[i]; key = n.getAttribute('data-k'); o = before[key]; r = n.getBoundingClientRect();
      if (!o || !r.width || !r.height) { continue; }
      var dx = (o.left - r.left) / k, dy = (o.top - r.top) / k, sx = o.width / r.width, sy = o.height / r.height;
      if (Math.abs(dx) < 1 && Math.abs(dy) < 1 && Math.abs(sx - 1) < 0.01 && Math.abs(sy - 1) < 0.01) { continue; }
      n.style.webkitTransformOrigin = '0 0'; n.style.transformOrigin = '0 0';
      setTr(n, 'none'); setTf(n, 'translate(' + dx + 'px,' + dy + 'px) scale(' + sx + ',' + sy + ')');
      moved.push(n);
      if (CARDS.indexOf(key) > -1) {            // il contenuto delle schede ricompare a mano a mano che la scheda arriva
        kids = n.children;
        for (j = 0; j < kids.length; j++) { kids[j].style.opacity = 0; setTr(kids[j], 'none'); fades.push(kids[j]); }
      }
    }
    var dk = $('deck');
    if (dk) { dk.style.opacity = 0; setTr(dk, 'none'); fades.push(dk); }
    void stage.offsetWidth;
    moved.forEach(function (x) { x.style.webkitTransition = '-webkit-transform ' + T_MS + 'ms ' + T_EASE; x.style.transition = 'transform ' + T_MS + 'ms ' + T_EASE; setTf(x, ''); });
    fades.forEach(function (x) { setTr(x, 'opacity ' + Math.round(T_MS * 0.55) + 'ms ease ' + Math.round(T_MS * 0.4) + 'ms'); x.style.opacity = 1; });
    setTimeout(function () {
      moved.forEach(function (x) { setTr(x, ''); setTf(x, ''); x.style.webkitTransformOrigin = ''; x.style.transformOrigin = ''; });
      fades.forEach(function (x) { setTr(x, ''); x.style.opacity = ''; });
    }, T_MS + Math.round(T_MS * 0.4) + 120);
  }
  // cambio pagina senza cambiare la disposizione: il contenuto a destra scorre di lato
  function slidePage(dir) {
    var dk = $('deck');
    if (!dk || !cfg) { buildPage(); return; }
    var k = stageK(), sr = stage.getBoundingClientRect(), r = dk.getBoundingClientRect(), old = dk.cloneNode(true), ids = old.querySelectorAll('[id]'), i;
    old.removeAttribute('id');
    for (i = 0; i < ids.length; i++) { ids[i].removeAttribute('id'); }
    old.style.position = 'absolute'; old.style.margin = '0'; old.style.zIndex = 3; old.style.pointerEvents = 'none';
    old.style.left = ((r.left - sr.left) / k) + 'px'; old.style.top = ((r.top - sr.top) / k) + 'px';
    old.style.width = (r.width / k) + 'px'; old.style.height = (r.height / k) + 'px';
    stage.appendChild(old);
    buildPage(true);
    var d = 90 * dir;
    setTr(dk, 'none'); setTf(dk, 'translateX(' + d + 'px)'); dk.style.opacity = 0;
    setTr(old, 'none'); setTf(old, 'translateX(0)'); old.style.opacity = 1;
    void stage.offsetWidth;
    var tr = 'transform ' + T_MS + 'ms ' + T_EASE + ', opacity ' + T_MS + 'ms ease', trw = '-webkit-transform ' + T_MS + 'ms ' + T_EASE + ', opacity ' + T_MS + 'ms ease';
    [dk, old].forEach(function (x) { x.style.webkitTransition = trw; x.style.transition = tr; });
    setTf(dk, 'translateX(0)'); dk.style.opacity = 1;
    setTf(old, 'translateX(' + (-d) + 'px)'); old.style.opacity = 0;
    setTimeout(function () { if (old.parentNode) { old.parentNode.removeChild(old); } setTr(dk, ''); setTf(dk, ''); dk.style.opacity = ''; }, T_MS + 80);
  }

  // cambio pagina: se cambia anche la modalita' (riposo <-> programma) c'e' la transizione
  function pageIdx(id) { var i; for (i = 0; i < cfg.pages.length; i++) { if (cfg.pages[i].id === id) { return i; } } return 0; }
  function goPage(k) {
    var prev = modeOf(), oi = pageIdx(page);
    if (k === page) { return; }
    var before = snap();
    page = k;
    if (prev !== modeOf()) { buildAll({ morph: before }); }
    else { slidePage(pageIdx(k) > oi ? 1 : -1); }
  }

  /* ---- orologio ---- */
  var DAYS = ['domenica', 'lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato'];
  var MONTHS = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
  function tick() {
    var d = new Date(), c = $('clock');
    if (!c) { return; }
    c.innerHTML = pad(d.getHours()) + ':' + pad(d.getMinutes()) + '<small>' + pad(d.getSeconds()) + '</small>';
    $('date').textContent = DAYS[d.getDay()] + ' ' + d.getDate() + ' ' + MONTHS[d.getMonth()];
  }
  setInterval(tick, 1000);

  /* ---- stato ---- */
  function render(s) {
    if (!$('cpuk')) { return; }
    var pal = PAL[theme], sd = orient === 'land' ? (modeOf() === 'idle' ? 54 : 50) : 60;
    $('cpuk').innerHTML = dial(s.stats.cpu, sd, 5, pal.acc, s.stats.cpu + '%', 13, 'CPU');
    $('ramk').innerHTML = dial(s.stats.ram, sd, 5, pal.acc, s.stats.ram + '%', 13, 'RAM');
    var sp = s.spotify, song, artist;
    if (!sp.running) { song = 'Spotify non aperto'; artist = 'Apri Spotify sul PC'; }
    else if (!sp.playing) { song = 'In pausa'; artist = 'Spotify'; }
    else { song = sp.title; artist = sp.artist || ' '; }
    $('song').textContent = song; $('artist').textContent = artist;
    $('c2').className = 'card' + (sp.playing ? '' : ' idle');
    $('ppbtn').innerHTML = ic(sp.playing ? 'pp' : 'play');
  }
  var dynApps = [];
  function fillApps(a) {
    a.innerHTML = '';
    cfg.volumeApps.concat(dynApps).forEach(function (v) { var d = el('div', 'app'); d.appendChild(control(v.id, v.label, 'sm')); a.appendChild(d); });
  }
  // app che stanno usando l'audio e non sono nell'elenco fisso (es. un gioco): la riga delle manopole si aggiorna
  function applyAudioApps(list) {
    var sig = JSON.stringify(list || []);
    if (sig === JSON.stringify(dynApps)) { return; }
    dynApps = list || [];
    var a = $('apps');
    if (a && cfg) { fillApps(a); Object.keys(ctls).forEach(function (k) { ctls[k].draw(); }); }
  }
  function applyVolumes(v) {
    var t = now(), k;
    for (k in v) {
      if (v.hasOwnProperty(k) && (lockUntil[k] || 0) < t) {
        vols[k] = v[k];
        if (ctls[k]) { ctls[k].draw(); }
      }
    }
  }

  /* ---- tira verso il basso per ricaricare (serve quando e' aperto dalla Home, senza barra dell'indirizzo) ---- */
  (function () {
    var ind = document.createElement('div'), sy = 0, sx = 0, on = false, dy = 0, pulling = false;
    ind.id = 'ptr'; ind.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-2.5-5.8M20 4v5h-5"/></svg>';
    document.body.appendChild(ind);
    function show(h) {
      var y = Math.min(h, 140) * 0.55 - 52, t = 'translateY(' + y + 'px) rotate(' + Math.min(h, 140) * 2.4 + 'deg)';
      ind.style.opacity = Math.min(1, h / 90); ind.style.webkitTransform = t; ind.style.transform = t;
    }
    function hide() { ind.style.opacity = 0; ind.style.webkitTransform = 'translateY(-60px)'; ind.style.transform = 'translateY(-60px)'; }
    var opt = false; try { var o = Object.defineProperty({}, 'passive', { get: function () { opt = true; } }); window.addEventListener('t', null, o); } catch (e) {}
    var NOPULL = '.pad,.pwheel,.jog,.sl,.fd,.kn,.ctl,.cvs,.pvmenu,.sx';
    document.addEventListener('touchstart', function (e) {
      on = false; pulling = false; dy = 0;
      if (e.touches.length !== 1) { return; }
      if (e.target.closest && e.target.closest(NOPULL)) { return; }
      sy = e.touches[0].clientY; sx = e.touches[0].clientX; on = true;
    }, opt ? { passive: true } : false);
    document.addEventListener('touchmove', function (e) {
      if (!on) { return; }
      var t = e.touches[0]; dy = t.clientY - sy;
      if (dy > 14 && dy > Math.abs(t.clientX - sx) * 1.2) { pulling = true; if (e.cancelable) { e.preventDefault(); } show(dy); }
    }, opt ? { passive: false } : false);
    document.addEventListener('touchend', function () {
      if (on && pulling && dy >= 110) { ind.className = 'spin'; show(110); setTimeout(function () { location.reload(); }, 150); }
      else { hide(); }
      on = false; pulling = false;
    }, false);
    document.addEventListener('touchcancel', function () { on = false; pulling = false; hide(); }, false);
  })();

  // se il server si e' aggiornato (nuova versione) la pagina si ricarica da sola
  var panelVer = '';
  function checkPanelVersion(p) {
    if (!p || !p.version) { return; }
    if (!panelVer) { panelVer = p.version; return; }
    if (p.version !== panelVer) {
      var last = 0; try { last = parseInt(sessionStorage.getItem('reloadAt'), 10) || 0; } catch (e) {}
      if (now() - last > 20000) { try { sessionStorage.setItem('reloadAt', String(now())); } catch (e) {} location.reload(); }
    }
  }

  function poll() {
    api('GET', '/api/state', null, function (err, s) {
      if (err || !s) {
        fails++;
        if (fails >= 3) { $('offline').className = 'show'; $('offaddr').textContent = 'Indirizzo usato da questa pagina: ' + location.host; }
      } else {
        fails = 0; $('offline').className = '';
        lastState = s;
        if (!PREVIEW && s.version !== cfgVersion) { loadConfig(); }
        else {
          if (!PREVIEW) { checkPanelVersion(s.panel); }
          render(s); applyAudioApps(s.audioApps); applyVolumes(s.volume || {}); renderClaude(s.claude);
          if (!PREVIEW && cfg && s.profile !== autoProfile) {
            autoProfile = s.profile;
            if (pageById(s.profile) && s.profile !== page) { goPage(s.profile); }
          }
        }
      }
      setTimeout(poll, err ? 3000 : 1000);
    });
  }

  function loadConfig() {
    api('GET', '/api/config', null, function (err, c) {
      if (err || !c) { return; }
      cfg = c; cfgVersion = c.version; padSpeed = c.padSpeed || 2;
      var saved = null;
      try { saved = localStorage.getItem('theme'); } catch (e) {}
      theme = THEMES.indexOf(saved) > -1 ? saved : (THEMES.indexOf(c.theme) > -1 ? c.theme : 'windows');
      orient = currentOrient();
      buildAll();
      if (PREVIEW && pendingPreview) { applyPreview(pendingPreview); }
    });
  }

  // anteprima: l'editor manda le pagine (anche non salvate), lo stile e la pagina da mostrare
  function applyPreview(m) {
    if (!cfg) { pendingPreview = m; return; }
    cfg.pages = m.pages; if (THEMES.indexOf(m.theme) > -1) { theme = m.theme; }
    page = m.page; dimLevel = 0; applyDim(); buildAll();
  }
  if (PREVIEW) {
    document.addEventListener('DOMContentLoaded', function () { document.body.style.pointerEvents = 'none'; });
    window.addEventListener('message', function (e) {
      if (e.origin !== location.origin || !e.data || e.data.type !== 'gdc-preview') { return; }
      applyPreview(e.data);
    });
  }

  function relayout() {
    var o = currentOrient();
    if (o !== orient) { orient = o; buildAll(); } else { fit(); }
  }
  function relayoutSoon() { relayout(); setTimeout(relayout, 120); setTimeout(relayout, 400); setTimeout(relayout, 900); setTimeout(relayout, 1800); }
  window.addEventListener('resize', relayoutSoon);
  window.addEventListener('orientationchange', relayoutSoon);
  window.addEventListener('pageshow', relayoutSoon);
  document.addEventListener('touchmove', function (e) { e.preventDefault(); }, { passive: false });
  document.addEventListener('gesturestart', function (e) { e.preventDefault(); });

  applyDim(); loadConfig(); poll();
})();
