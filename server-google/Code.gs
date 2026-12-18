/**
 * Escape Room Sepsi - raccolta anonima dei risultati in un Foglio Google.
 *
 * Va incollato nell'editor Apps Script di un Foglio Google (Estensioni > Apps Script)
 * di un account creato apposta. Istruzioni passo per passo: docs/GOOGLE.md.
 *
 * Ogni partita arriva come una riga anonima: niente nomi, niente codici delle squadre,
 * niente orario (solo la data). La riga viene inserita in una posizione a caso del foglio,
 * così l'ordine delle righe non dice chi ha finito quando.
 *
 * La chiave del supervisore si imposta in Impostazioni progetto > Proprietà script,
 * nome CHIAVE. Non scriverla mai in questo file.
 */

var FOGLIO = 'Risultati';
var MAX_CAMPI = 300;
var VIETATI = { nome: 1, cognome: 1, squadra: 1, email: 1, telefono: 1, ricevuto: 1, controllo: 1, informativa: 1 };

function chiave_() {
  return PropertiesService.getScriptProperties().getProperty('CHIAVE') || '';
}

function risposta_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function valore_(v) {
  if (typeof v === 'number' && isFinite(v)) return v;
  if (typeof v === 'boolean') return v ? 1 : 0;
  v = String(v == null ? '' : v).slice(0, 80);
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    var d = JSON.parse(e.postData.contents);
    lock.waitLock(20000);
    return risposta_(salva_(d));
  } catch (err) {
    return risposta_({ ok: false, errore: 'formato' });
  } finally {
    try { lock.releaseLock(); } catch (x) {}
  }
}

function salva_(r) {
  if (!r || typeof r !== 'object' || typeof r.id !== 'string' || !/^[A-Za-z0-9_-]{4,40}$/.test(r.id)) {
    return { ok: false, errore: 'formato' };
  }
  if (r.corso === 'prova libera') return { ok: false, errore: 'prova libera' };
  r.data_ora = String(r.data_ora || '').slice(0, 10);

  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(FOGLIO) || ss.insertSheet(FOGLIO);
  var ultima = sh.getLastRow();
  var intest = ultima > 0 ? sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0] : [];
  Object.keys(r).forEach(function (k) {
    if (intest.length >= MAX_CAMPI) return;
    if (!/^[a-z0-9_]{1,40}$/.test(k) || VIETATI[k]) return;
    if (intest.indexOf(k) < 0) intest.push(k);
  });
  sh.getRange(1, 1, 1, intest.length).setValues([intest]);

  var iId = intest.indexOf('id');
  if (ultima > 1 && iId >= 0) {
    var ids = sh.getRange(2, iId + 1, ultima - 1, 1).getValues();
    for (var i = 0; i < ids.length; i++) if (String(ids[i][0]) === r.id) return { ok: true, doppione: true };
  }

  var riga = intest.map(function (k) {
    return VIETATI[k] || !Object.prototype.hasOwnProperty.call(r, k) ? '' : valore_(r[k]);
  });
  var pos;
  if (ultima < 2) {
    pos = 2;
  } else {
    var dopo = 1 + Math.floor(Math.random() * ultima); // tra la riga 1 (intestazione) e l'ultima
    sh.insertRowAfter(dopo);
    pos = dopo + 1;
  }
  var dest = sh.getRange(pos, 1, 1, riga.length);
  dest.setNumberFormat('@');
  dest.setValues([riga]);
  return { ok: true };
}

function doGet(e) {
  var k = (e && e.parameter && e.parameter.chiave) || '';
  if (!chiave_() || k !== chiave_()) return risposta_({ ok: false, errore: 'chiave' });
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(FOGLIO);
  if (!sh || sh.getLastRow() < 2) return risposta_([]);
  var v = sh.getRange(1, 1, sh.getLastRow(), sh.getLastColumn()).getValues();
  var intest = v.shift();
  var out = v.map(function (riga) {
    var o = {};
    intest.forEach(function (k, i) {
      if (!k || VIETATI[k]) return;
      var x = riga[i];
      o[k] = x instanceof Date ? x.toISOString().slice(0, 10) : x;
    });
    return o;
  }).filter(function (o) { return o.id; });
  return risposta_(out);
}

// Prova dall'editor: scegli provaScrittura e premi Esegui. Poi cancella la riga di prova.
function provaScrittura() {
  var esito = salva_({ id: 'prova' + Math.random().toString(36).slice(2, 10), data_ora: '2026-01-01', corso: 'PROVA', esito: 'prova' });
  Logger.log(JSON.stringify(esito));
}
