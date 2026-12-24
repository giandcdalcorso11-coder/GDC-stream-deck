'use strict';
// Gira dentro le pagine di claude.ai: legge nome sessione, progetto, contesto e (una scheda alla volta) i limiti di utilizzo.
(function () {
  if (window.__gdcPanel) { return; }
  window.__gdcPanel = true;

  function isCode() { return /^\/code\/session_/.test(location.pathname); }
  function isChat() { return /^\/chat\//.test(location.pathname); }
  var IGN = ['', 'login', 'logout', 'settings', 'onboarding', 'new', 'recents', 'api', 'download', 'upgrade', 'magic-link', 'verify', 'sso-callback', 'oauth'];
  function isOtherSection() { return !isCode() && !isChat() && !isProjectPage() && IGN.indexOf((location.pathname.split('/')[1] || '').toLowerCase()) < 0; }
  // una chat di Claude Design: l'indirizzo ha #page-... oppure ?artifact=... e nella pagina c'e' la tela con le tavole da disegno
  function isDesign() {
    if (/#page-/.test(location.hash)) { return true; }
    return /[?&]artifact=/.test(location.search) && /tavola da disegno|Scegli design system|trasformala in un design|artboard|design system/i.test(bodyText());
  }
  function isProjectPage() { return /^\/project\//.test(location.pathname); }
  function pageTitle() { return (document.title || '').replace(/\s*[-\u2013|]\s*Claude.*$/, '').trim(); }
  // testo scritto direttamente nell'elemento (ignora le icone e gli altri elementi dentro): "Nome <svg freccia>" -> "Nome"
  function ownText(e) {
    var t = '', n = e.childNodes, i;
    for (i = 0; i < n.length; i++) { if (n[i].nodeType === 3) { t += n[i].nodeValue; } }
    return t.replace(/\s+/g, ' ').trim();
  }
  function bodyText() { return (document.body && document.body.innerText) || ''; }

  // tutti i punti dove il sito potrebbe mostrare il contesto: testo, aria-label, title, barre di avanzamento, anelli con tooltip
  var CTXRE = /(?:contest|context)/i;
  function ctxSources() {
    var out = [], els = document.querySelectorAll('[aria-label], [title], [role="progressbar"], [aria-valuenow], [data-tooltip], [data-tip], meter, progress'), i, e, a, v, k, names = ['aria-label', 'title', 'data-tooltip', 'data-tip', 'aria-valuetext'];
    for (i = 0; i < els.length && out.length < 40; i++) {
      e = els[i];
      for (k = 0; k < names.length; k++) {
        a = e.getAttribute(names[k]);
        if (a && CTXRE.test(a) && /\d/.test(a)) { out.push({ via: names[k], text: a.slice(0, 120) }); }
      }
      if (e.getAttribute('role') === 'progressbar' || e.hasAttribute('aria-valuenow') || /^(METER|PROGRESS)$/.test(e.tagName)) {
        v = e.getAttribute('aria-valuenow') || e.value;
        var lab = (e.getAttribute('aria-label') || '') + ' ' + (e.getAttribute('aria-labelledby') ? (document.getElementById(e.getAttribute('aria-labelledby')) || {}).textContent : '') + ' ' + ((e.parentElement && e.parentElement.innerText) || '').slice(0, 80);
        if (v != null && v !== '' && CTXRE.test(lab)) { out.push({ via: 'progress', text: String(v) + ' | ' + lab.trim().slice(0, 100), value: parseFloat(v), max: parseFloat(e.getAttribute('aria-valuemax') || e.max || 100) }); }
      }
    }
    return out;
  }
  function readContext() {
    var t = bodyText(), m;
    // 1) "Contesto 42%" / "Context: 42%"
    m = /(?:Contesto|Context)[^\d%]{0,12}(\d{1,3})\s*%/i.exec(t);
    if (m) { return parseInt(m[1], 10); }
    // 2) "42% del contesto" / "42% of context" / "42% context used" / "contesto usato: 42%"
    m = /(\d{1,3})\s*%\s*(?:del\s+|of\s+(?:the\s+)?)?(?:contesto|context)/i.exec(t) || /(?:contesto|context)[^\n]{0,40}?(\d{1,3})\s*%/i.exec(t);
    if (m) { return parseInt(m[1], 10); }
    // 3) attributi / barre di avanzamento
    var src = ctxSources(), i, p;
    for (i = 0; i < src.length; i++) {
      if (src[i].value != null && !isNaN(src[i].value)) { return Math.max(0, Math.min(100, Math.round(src[i].value * 100 / (src[i].max || 100)))); }
      p = /(\d{1,3})\s*%/.exec(src[i].text);
      if (p) { return parseInt(p[1], 10); }
    }
    return null;
  }

  // nome della sessione: il primo testo "foglia" nella barra in alto dell'area principale
  function headerCandidates() {
    var out = [], els = document.querySelectorAll('button, h1, h2, span, div, a');
    var minLeft = window.innerWidth > 900 ? 235 : 0;
    for (var i = 0; i < els.length; i++) {
      var e = els[i];
      var t = ownText(e);
      if (t.length < 2 || t.length > 80) { continue; }
      var r = e.getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || r.top < 2 || r.top > 75 || r.left < minLeft || r.height > 50) { continue; }
      if (window.innerWidth > 900 && r.left > window.innerWidth * 0.62) { continue; }   // pannello destro (Ambiente, Contesto...): non e' il nome
      out.push({ text: t, top: Math.round(r.top), left: Math.round(r.left), btn: !!(e.closest && e.closest('button, [role="button"]')) });
    }
    out.sort(function (a, b) { return a.top - b.top || a.left - b.left; });
    return out;
  }
  // frasi di stato che compaiono in alto (non sono il nome della sessione)
  var WORKING = /sta rispondendo|is responding|sta pensando|is thinking/i, DONE = /ha terminato la risposta|finished responding/i;
  function isNoise(t) {
    return WORKING.test(t) || DONE.test(t) || /^claude\//.test(t) || ['Code', 'Chat', 'Nuovo', 'Cerca', 'Artefatti', 'Plugin', 'Altro', 'Ambiente', 'Environment', 'Contesto', 'Context', 'Output', 'Modifiche', 'Connettori'].indexOf(t) > -1;
  }
  function readName() {
    if (isChat() || isProjectPage() || isOtherSection()) { return pageTitle(); }
    var c = headerCandidates(), i, ok = [];
    for (i = 0; i < c.length; i++) { if (!isNoise(c[i].text)) { ok.push(c[i]); } }
    for (i = 0; i < ok.length; i++) { if (ok[i].btn) { return ok[i].text; } }   // il nome e' un pulsante (menu della sessione)
    return ok.length ? ok[0].text : '';
  }
  // la sessione sta rispondendo? (frase di stato in alto o in una regione "live")
  function isWorking() {
    var live = document.querySelectorAll('[aria-live], [role="status"]'), i;
    for (i = 0; i < live.length; i++) { if (WORKING.test(live[i].textContent || '')) { return true; } }
    var c = headerCandidates();
    for (i = 0; i < c.length; i++) { if (WORKING.test(c[i].text)) { return true; } }
    return false;
  }
  // Claude ha bisogno di te? (richiesta di autorizzazione o domanda): pulsanti "Consenti/Nega" visibili, o frasi di attesa
  var ASK_BTN = /^(consenti|allow|approva|approve|accetta|nega|deny|rifiuta|reject|si, procedi|yes, proceed)\b/i;
  var ASK_TXT = /in attesa (di|della) (tua |una )?(risposta|approvazione|autorizzazione|conferma)|waiting for (your )?(input|approval|permission|response)|ha bisogno (di|del)/i;
  function isNeeding() {
    var bs = document.querySelectorAll('button, [role="button"]'), i, n = 0;
    for (i = 0; i < bs.length; i++) {
      var r = bs[i].getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || r.bottom < 0 || r.top > window.innerHeight) { continue; }
      if (ASK_BTN.test((bs[i].textContent || '').replace(/\s+/g, ' ').trim())) { n++; }
    }
    if (n >= 2) { return true; }
    // domanda a scelta (opzioni selezionabili in primo piano) o finestra di dialogo aperta nell'area principale
    var opts = 0, sel = document.querySelectorAll('[role="radio"], [role="option"], input[type="radio"], [role="menuitemradio"], [role="checkbox"]');
    for (i = 0; i < sel.length; i++) {
      var q = sel[i].getBoundingClientRect();
      if (q.width > 0 && q.height > 0 && q.top >= 0 && q.top < window.innerHeight && q.left > (window.innerWidth > 900 ? 235 : 0)) { opts++; }
    }
    if (opts >= 2) { return true; }
    var dl = document.querySelectorAll('[role="alertdialog"]');
    for (i = 0; i < dl.length; i++) { var d = dl[i].getBoundingClientRect(); if (d.width > 0 && d.height > 0) { return true; } }
    var skip = 0;
    for (i = 0; i < bs.length; i++) {
      var rr = bs[i].getBoundingClientRect();
      if (rr.width > 0 && rr.height > 0 && /^(salta|skip|invia risposta|submit answer|altro|other)$/i.test((bs[i].textContent || '').replace(/\s+/g, ' ').trim())) { skip++; }
    }
    if (skip >= 1 && opts >= 1) { return true; }
    var live = document.querySelectorAll('[aria-live], [role="status"], [role="alert"]');
    for (i = 0; i < live.length; i++) { if (ASK_TXT.test(live[i].textContent || '')) { return true; } }
    return false;
  }

  // per la diagnostica: cosa c'e' in primo piano che potrebbe essere una domanda o una richiesta
  function askInfo() {
    var out = { buttons: [], roles: {} }, bs = document.querySelectorAll('button, [role="button"]'), i;
    for (i = 0; i < bs.length; i++) {
      var r = bs[i].getBoundingClientRect(), t = (bs[i].textContent || '').replace(/\s+/g, ' ').trim();
      if (r.width > 0 && r.height > 0 && r.top >= 0 && r.top < window.innerHeight && t && t.length < 60 && r.left > 235) { out.buttons.push(t + ' @' + Math.round(r.top)); }
    }
    out.buttons = out.buttons.slice(-40);
    ['radio', 'option', 'dialog', 'alertdialog', 'radiogroup', 'listbox', 'checkbox', 'status', 'alert'].forEach(function (k) {
      out.roles[k] = document.querySelectorAll('[role="' + k + '"]').length;
    });
    out.radios = document.querySelectorAll('input[type="radio"]').length;
    var t = bodyText(); out.tail = t.slice(-500);
    return out;
  }

  // progetto = repository mostrato nel pannello a destra (primo "proprietario/nome" dopo "Ambiente")
  function readProject() {
    var t = bodyText(), k = t.search(/Ambiente|Environment/i);
    var re = /([A-Za-z0-9_.-]{2,}\/[A-Za-z0-9_.-]{2,})/g, m, rest = k > -1 ? t.slice(k) : t;
    while ((m = re.exec(rest))) {
      if (/^claude\//i.test(m[1]) || /\.(exe|js|css|py|zip|json|html|md)$/i.test(m[1])) { continue; }   // branch o file, non il repository
      return m[1].split('/')[1].replace(/\.$/, '');
    }
    return '';
  }

  // gruppo = intestazione della barra laterale sopra la riga della sessione (testo piu' piccolo delle righe)
  // righe della barra laterale (testo, posizione, corpo del carattere, se e' un'intestazione apribile/richiudibile)
  function sideRows() {
    var els = document.querySelectorAll('div, span, a, button, p'), rows = [], i;
    for (i = 0; i < els.length; i++) {
      var e = els[i];
      var t = ownText(e);
      if (t.length < 2 || t.length > 60) { continue; }
      var r = e.getBoundingClientRect();
      if (r.width === 0 || r.height === 0 || r.left > 260 || r.top < 90) { continue; }
      rows.push({ text: t, top: r.top, fs: parseFloat(getComputedStyle(e).fontSize) || 0, exp: !!(e.closest && e.closest('[aria-expanded]')) });
    }
    rows.sort(function (a, b) { return a.top - b.top; });
    return rows;
  }
  function readGroup(name) {
    if (!name || window.innerWidth <= 900) { return ''; }
    var rows = sideRows(), i, target = -1;
    for (i = 0; i < rows.length; i++) { if (rows[i].text === name) { target = i; break; } }
    if (target < 0) { return ''; }
    // 1) l'intestazione del gruppo: la riga piu' vicina sopra, con carattere piu' piccolo e con la freccetta per aprire/chiudere
    for (i = target - 1; i >= 0; i--) { if (rows[i].exp && rows[i].fs > 0 && rows[i].fs < rows[target].fs - 0.4) { return rows[i].text; } }
    // 2) altrimenti la riga piu' vicina con carattere piu' piccolo, ignorando numeri e sigle di una o due lettere (contatori, etichette)
    for (i = target - 1; i >= 0; i--) {
      if (rows[i].fs > 0 && rows[i].fs < rows[target].fs - 0.4 && rows[i].text.length > 2 && !/^[\d\s.,+\-\u2212%]+$/.test(rows[i].text)) { return rows[i].text; }
    }
    return '';
  }

  // il titolo della scheda diventa il nome della sessione: cosi' il server riconosce la finestra di Edge dal suo titolo (e le schede si distinguono)
  function markTitle(name) {
    if (!name || !isCode()) { return; }
    var want = name + ' - Claude Code';
    if (document.title !== want) { document.title = want; }
  }

  // nome del progetto: nella pagina del progetto e' il titolo; in una chat del progetto e' il link a /project/... nella barra in alto
  function readProjName() {
    if (isProjectPage()) { return pageTitle(); }
    if (!isChat()) { return ''; }
    if (convProject()) { return convProject(); }
    var as = document.querySelectorAll('a[href*="/project/"]'), i;
    for (i = 0; i < as.length; i++) {
      var r = as[i].getBoundingClientRect(), t = (as[i].textContent || '').replace(/\s+/g, ' ').trim();
      if (t && r.top > 0 && r.top < 80 && r.left > 235 && t.length < 80) { return t; }
    }
    return '';
  }

  // progetto di una chat: dalle informazioni che il sito stesso usa per la conversazione (una richiesta ogni tanto, poi in memoria)
  var convInfo = {};    // id conversazione -> { name, projName, ts }
  async function loadConv() {
    var m = /^\/chat\/([0-9a-f-]{20,})/.exec(location.pathname);
    if (!m) { return; }
    var id = m[1], c = convInfo[id];
    if (c && (c.projName || Date.now() - c.ts < 60000)) { return; }
    convInfo[id] = { name: c ? c.name : '', projName: c ? c.projName : '', ts: Date.now() };
    try {
      var org = (document.cookie.match(/lastActiveOrg=([^;]+)/) || [])[1];
      if (!org) { return; }
      var r = await fetch('/api/organizations/' + org + '/chat_conversations/' + id, { credentials: 'include' });
      if (!r.ok) { return; }
      var j = await r.json(), pn = '';
      if (j.project && j.project.name) { pn = j.project.name; }
      else if (j.project_uuid) {
        var rp = await fetch('/api/organizations/' + org + '/projects/' + j.project_uuid, { credentials: 'include' });
        if (rp.ok) { pn = (await rp.json()).name || ''; }
      }
      convInfo[id] = { name: j.name || '', projName: pn, ts: Date.now() };
    } catch (e) { /* si ripiega sul testo della pagina */ }
  }
  function convProject() {
    var m = /^\/chat\/([0-9a-f-]{20,})/.exec(location.pathname);
    return (m && convInfo[m[1]] && convInfo[m[1]].projName) || '';
  }

  function sendPage() {
    if (!isCode() && !isChat() && !isProjectPage() && !isOtherSection()) { return; }
    if (isChat()) { loadConv(); }
    try {
      var nm = readName(); markTitle(nm);
      chrome.runtime.sendMessage({ type: 'page', info: { working: isWorking(), needs: isCode() && isNeeding(), design: isChat() && isDesign(), name: nm, group: isCode() ? readGroup(nm) : '', project: isCode() ? readProject() : '', context: isCode() ? readContext() : null, projName: readProjName(), ts: Date.now() } });
    } catch (e) { clearInterval(timer); clearInterval(utimer); } // estensione ricaricata: questa copia si ferma
  }

  // ---- limiti di utilizzo: prima l'API interna del sito, poi (se serve) il testo della pagina
  function scrapeUsage() {
    var t = bodyText();
    var five = /(?:Sessione corrente|Limite di 5 ore|Current session|5-hour)[\s\S]{0,160}?(\d{1,3})\s*%/i.exec(t);
    var week = /(?:Questa settimana|Settimanale|This week|Weekly)[\s\S]{0,200}?(\d{1,3})\s*%/i.exec(t);
    if (!five && !week) { return null; }
    var resets = []; t.replace(/(?:Si azzera|Resets)\s+([^\n]+)/gi, function (_, x) { resets.push(x.trim()); return ''; });
    return { fiveHour: five ? { pct: +five[1], resetsAt: '', label: resets[0] || '' } : null,
             week: week ? { pct: +week[1], resetsAt: '', label: resets[1] || '' } : null, source: 'dom' };
  }
  async function fetchUsage() {
    var u;
    try {
      var org = (document.cookie.match(/lastActiveOrg=([^;]+)/) || [])[1];
      if (!org) {
        var ro = await fetch('/api/organizations', { credentials: 'include' });
        var jo = await ro.json();
        org = (jo.filter(function (o) { return o.uuid; })[0] || {}).uuid;
      }
      var r = await fetch('/api/organizations/' + org + '/usage', { credentials: 'include' });
      if (!r.ok) { throw new Error('HTTP ' + r.status); }
      var j = await r.json();
      var f = j.five_hour, w = j.seven_day;
      if (!f && !w) { throw new Error('formato inatteso: ' + Object.keys(j).join(',')); }
      u = { fiveHour: f ? { pct: +f.utilization, resetsAt: f.resets_at || '' } : null,
            week: w ? { pct: +w.utilization, resetsAt: w.resets_at || '' } : null, source: 'api' };
    } catch (e) {
      u = scrapeUsage() || { fiveHour: null, week: null, error: String(e && e.message || e), source: 'api' };
    }
    chrome.runtime.sendMessage({ type: 'usage', usage: u });
  }
  // una sola scheda alla volta aggiorna i limiti (al massimo ogni ~80 s)
  async function maybeUsage() {
    try {
      var s = await chrome.storage.local.get('usageTs');
      if (Date.now() - (s.usageTs || 0) < 80000) { return; }
      await chrome.storage.local.set({ usageTs: Date.now() });
      fetchUsage();
    } catch (e) { clearInterval(timer); clearInterval(utimer); }
  }

  // diagnostica: la usa il popup per aiutare a correggere le letture se il sito cambia
  chrome.runtime.onMessage.addListener(function (m, s, reply) {
    if (m.type !== 'diag') { return; }
    var t = bodyText(), i = t.search(/Contesto|Context/i);
    var st = isWorking();
    reply({ url: location.pathname, projName: readProjName(), conv: convInfo, name: readName(), group: readGroup(readName()), project: readProject(), context: readContext(),
      header: headerCandidates().slice(0, 12), nearContext: i > -1 ? t.slice(Math.max(0, i - 20), i + 60) : '(parola "Contesto" non trovata)', ctxSources: ctxSources(), sideNear: (function () { var rs = sideRows(), n = readName(), k, o = []; for (k = 0; k < rs.length; k++) { if (rs[k].text === n) { return rs.slice(Math.max(0, k - 8), k + 2).map(function (x) { return x.text + ' | ' + x.fs + 'px | ' + (x.exp ? 'apribile' : '-'); }); } } return rs.slice(0, 10).map(function (x) { return x.text + ' | ' + x.fs + 'px | ' + (x.exp ? 'apribile' : '-'); }); })(), pctNear: (function () { var r = [], re = /[^\n]{0,30}\d{1,3}\s*%[^\n]{0,30}/g, x; while ((x = re.exec(t)) && r.length < 12) { r.push(x[0].trim()); } return r; })(),
      usageDom: scrapeUsage(), working: st, needs: isNeeding(), ask: askInfo(), headerAll: headerCandidates().slice(0, 20) });
  });

  var lastObs = 0;
  try { new MutationObserver(function () { var n = Date.now(); if (n - lastObs > 3000) { lastObs = n; sendPage(); } }).observe(document.body, { childList: true, subtree: true, characterData: true }); } catch (e) {}
  var timer = setInterval(sendPage, 5000), utimer = setInterval(maybeUsage, 30000);
  sendPage(); maybeUsage();
  document.addEventListener('visibilitychange', sendPage);
})();
