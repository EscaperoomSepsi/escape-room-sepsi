/**
 * Escape Room Sepsi - raccolta dei risultati in un Foglio Google.
 *
 * Va incollato nell'editor Apps Script di un Foglio Google (Estensioni > Apps Script)
 * di un account creato apposta. Istruzioni passo per passo: docs/GOOGLE.md.
 *
 * - POST con un risultato: scrive una riga nel foglio "Risultati".
 * - POST con {azione:"codici", chiave, corso, codici:[...]}: registra i codici nel foglio "Codici".
 * - GET ?chiave=...: restituisce tutti i risultati al cruscotto del supervisore.
 *
 * La chiave del supervisore si imposta in Impostazioni progetto > Proprietà script,
 * nome CHIAVE. Non scriverla mai in questo file.
 */

var FOGLIO_RISULTATI = 'Risultati';
var FOGLIO_CODICI = 'Codici';
var MAX_CAMPI = 120;
var ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function chiave_() {
  return PropertiesService.getScriptProperties().getProperty('CHIAVE') || '';
}

function risposta_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function foglio_(nome, intestazione) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(nome);
  if (!sh) {
    sh = ss.insertSheet(nome);
    if (intestazione) sh.appendRow(intestazione);
  }
  return sh;
}

// Testo sicuro per il foglio: niente formule, lunghezza limitata.
function valore_(v) {
  if (typeof v === 'number' && isFinite(v)) return v;
  if (typeof v === 'boolean') return v ? 1 : 0;
  v = String(v == null ? '' : v).slice(0, 200);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function controlloCodice_(c) {
  var m = /^([A-Z0-9]{2,10})-([A-HJ-NP-Z2-9]{4})([A-HJ-NP-Z2-9])$/.exec(c || '');
  if (!m) return false;
  var b = m[1] + '-' + m[2], t = 0;
  for (var i = 0; i < b.length; i++) t += (i + 1) * b.charCodeAt(i);
  return ALFABETO.charAt(t % 32) === m[3];
}

function codiciRegistrati_() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(FOGLIO_CODICI);
  var out = {};
  if (!sh || sh.getLastRow() < 2) return null;
  sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues().forEach(function (r) { out[String(r[0])] = 1; });
  return out;
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    var d = JSON.parse(e.postData.contents);
    lock.waitLock(20000);
    if (d && d.azione === 'codici') return risposta_(registraCodici_(d));
    return risposta_(salvaRisultato_(d));
  } catch (err) {
    return risposta_({ ok: false, errore: 'formato' });
  } finally {
    try { lock.releaseLock(); } catch (x) {}
  }
}

function registraCodici_(d) {
  if (!chiave_() || d.chiave !== chiave_()) return { ok: false, errore: 'chiave' };
  var sh = foglio_(FOGLIO_CODICI, ['codice', 'corso', 'registrato']);
  var esistenti = codiciRegistrati_() || {};
  var righe = [];
  (d.codici || []).slice(0, 500).forEach(function (c) {
    c = String(c).toUpperCase();
    if (controlloCodice_(c) && !esistenti[c]) {
      righe.push([c, valore_(d.corso), new Date().toISOString()]);
      esistenti[c] = 1;
    }
  });
  if (righe.length) {
    var r = sh.getRange(sh.getLastRow() + 1, 1, righe.length, 3);
    r.setNumberFormat('@');
    r.setValues(righe);
  }
  return { ok: true, n: righe.length };
}

function salvaRisultato_(r) {
  if (!r || typeof r !== 'object' || typeof r.id !== 'string' || !/^[A-Za-z0-9_-]{4,40}$/.test(r.id)) {
    return { ok: false, errore: 'formato' };
  }
  var sh = foglio_(FOGLIO_RISULTATI, null);
  var ultima = sh.getLastRow();
  var intest = ultima > 0 ? sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0] : [];
  if (!intest.length) intest = ['ricevuto', 'controllo'];
  Object.keys(r).slice(0, MAX_CAMPI).forEach(function (k) {
    k = String(k).slice(0, 40);
    if (intest.indexOf(k) < 0) intest.push(k);
  });
  sh.getRange(1, 1, 1, intest.length).setValues([intest]);

  var iId = intest.indexOf('id'), iSq = intest.indexOf('squadra');
  var squadra = String(r.squadra || '').toUpperCase();
  var controllo = '';
  if (ultima > 1) {
    var dati = sh.getRange(2, 1, ultima - 1, intest.length).getValues();
    for (var i = 0; i < dati.length; i++) {
      if (String(dati[i][iId]) === r.id) return { ok: true, doppione: true };
      if (squadra && iSq >= 0 && String(dati[i][iSq]).toUpperCase() === squadra) controllo = 'codice già usato';
    }
  }
  if (!squadra) controllo = 'senza codice';
  else if (!controlloCodice_(squadra)) controllo = 'codice non valido';
  else if (!controllo) {
    var reg = codiciRegistrati_();
    if (reg && !reg[squadra]) controllo = 'codice non registrato';
  }

  var riga = intest.map(function (k) {
    if (k === 'ricevuto') return new Date().toISOString();
    if (k === 'controllo') return controllo;
    return Object.prototype.hasOwnProperty.call(r, k) ? valore_(r[k]) : '';
  });
  var dest = sh.getRange(sh.getLastRow() + 1, 1, 1, riga.length);
  dest.setNumberFormat('@');
  dest.setValues([riga]);
  return { ok: true, controllo: controllo };
}

function doGet(e) {
  var k = (e && e.parameter && e.parameter.chiave) || '';
  if (!chiave_() || k !== chiave_()) return risposta_({ ok: false, errore: 'chiave' });
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(FOGLIO_RISULTATI);
  if (!sh || sh.getLastRow() < 2) return risposta_([]);
  var v = sh.getRange(1, 1, sh.getLastRow(), sh.getLastColumn()).getValues();
  var intest = v.shift();
  var out = v.map(function (riga) {
    var o = {};
    intest.forEach(function (k, i) {
      var x = riga[i];
      o[k] = x instanceof Date ? x.toISOString() : x;
    });
    return o;
  }).filter(function (o) { return o.id; });
  return risposta_(out);
}

// Prova dall'editor: esegue questa funzione e controlla che nel foglio compaia una riga di prova.
function provaScrittura() {
  var esito = salvaRisultato_({ id: 'prova' + Date.now().toString(36), data_ora: new Date().toISOString(), squadra: '', corso: 'prova', esito: 'prova' });
  Logger.log(JSON.stringify(esito));
}
