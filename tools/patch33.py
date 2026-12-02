"""Codici squadra, prova libera, generatore di codici e filtro per corso nel cruscotto, invio compatibile con Google Apps Script."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'index.html')
s = open(P, encoding='utf8').read()
E = lambda t: t.replace("\\", "\\\\").replace("'", "\\'")
J = lambda t: "'" + E(t) + "'"


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


assert 'function codeOk' not in s

# ---------- codici: formato SIGLA-XXXXC, C = carattere di controllo ----------
CODE = (
    "var CODE_ABC='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';\n"
    "function codeNorm(v){return String(v||'').toUpperCase().replace(/\\s+/g,'').replace(/[^A-Z0-9-]/g,'')}\n"
    "function codeSum(b){var t=0;for(var i=0;i<b.length;i++)t+=(i+1)*b.charCodeAt(i);return CODE_ABC.charAt(t%32)}\n"
    "function codeOk(c){var m=/^([A-Z0-9]{2,10})-([A-HJ-NP-Z2-9]{4})([A-HJ-NP-Z2-9])$/.exec(c||'');return !!m&&codeSum(m[1]+'-'+m[2])===m[3]}\n"
    "function codeNew(prefix,used){var b,c,g=0;do{b='';for(var i=0;i<4;i++)b+=CODE_ABC.charAt(Math.floor(Math.random()*32));c=prefix+'-'+b;c+=codeSum(c);g++}while(used[c]&&g<500);used[c]=1;return c}\n")
rep("var CFG=window.ERS_CONFIG||{};\n", "var CFG=window.ERS_CONFIG||{};\n" + CODE)

# invio come testo semplice: evita la richiesta preliminare che Google Apps Script non accetta
rep("fetch(CFG.endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(rec)})",
    "fetch(CFG.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(rec)})")
rep("return limitT(fetch(CFG.endpoint+'?chiave='+encodeURIComponent(pref('ers_key'))),10000).then(function(r){return r&&r.ok?r.json():null},function(){return null}).then(function(a){return Array.isArray(a)?a.filter(function(x){return x&&x.id}):null},function(){return null})",
    "CFG._err='';return limitT(fetch(CFG.endpoint+'?chiave='+encodeURIComponent(pref('ers_key'))),10000).then(function(r){return r&&r.ok?r.json():null},function(){return null}).then(function(a){if(a&&a.errore)CFG._err=a.errore;return Array.isArray(a)?a.filter(function(x){return x&&x.id}):null},function(){return null})")
# niente invio per la prova libera
rep("function epFlush(){if(!CFG.endpoint)return;var m=sentGet();localGet().forEach(function(r){if(r&&r.id&&!m[r.id])epSave(r)})}",
    "function isFree(r){return !r||!r.squadra||r.corso==='prova libera'}\n"
    "function epFlush(){if(!CFG.endpoint)return;var m=sentGet();localGet().forEach(function(r){if(r&&r.id&&!m[r.id]&&!isFree(r))epSave(r)})}")
rep("function remoteSave(rec){return cap('db').then(function(db){if(!db)return epSave(rec);",
    "function remoteSave(rec){if(isFree(rec))return Promise.resolve(false);return cap('db').then(function(db){if(!db)return epSave(rec);")

# ---------- schermata iniziale ----------
rep("var r=el('div','form','<label for=\"team\">Nome della squadra<input type=\"text\" id=\"team\" maxlength=\"30\" placeholder=\"es. Squadra 1\"></label>'",
    "var r=el('div','form','<label for=\"team\">'+" + J("Codice della squadra") + "+'<input type=\"text\" id=\"team\" maxlength=\"16\" autocomplete=\"off\" autocapitalize=\"characters\" spellcheck=\"false\" placeholder=\"'+" + J("es. SEPSI1226-K7Q4M") + "+'\"></label>'")
rep("    +'<label for=\"ncomp\">Numero di componenti<input type=\"number\" id=\"ncomp\" min=\"1\" max=\"30\" inputmode=\"numeric\"></label>'\n    +'<label for=\"corso\">Corso o edizione<input type=\"text\" id=\"corso\" maxlength=\"40\" placeholder=\"es. ECM sepsi 2027, ed. 1\"></label>');",
    "    +'<label for=\"ncomp\">Numero di componenti<input type=\"number\" id=\"ncomp\" min=\"1\" max=\"30\" inputmode=\"numeric\"></label>');")
rep("  c.appendChild(el('p','muted','Non scrivete nomi e cognomi: alla fine il risultato del gruppo viene archiviato per il corso.'));\n  var b=el('button','primary','Iniziamo a giocare');b.type='button';\n  b.onclick=function(){var t=$('team').value.trim(),pr=$('prof').value,n=parseInt($('ncomp').value,10),co=$('corso').value.trim();pref('ers_corso',co);reset();S.team=t;S.prof=pr;S.n=(n>0&&n<=30)?n:'';S.corso=co;hud.hidden=false;enter()};\n  c.appendChild(b);",
    "  c.appendChild(el('p','muted'," + J("Ogni squadra usa il codice ricevuto dal docente, diverso per ogni squadra: niente nomi. L'elenco che collega codici e squadre resta al docente.") + "));\n"
    "  var cmsg=el('p','note ko');cmsg.hidden=true;cmsg.id='codeMsg';cmsg.setAttribute('aria-live','polite');c.appendChild(cmsg);\n"
    "  var go=function(code){var pr=$('prof').value,n=parseInt($('ncomp').value,10);reset();S.team=code;S.corso=code?code.split('-')[0]:'prova libera';S.prof=pr;S.n=(n>0&&n<=30)?n:'';hud.hidden=false;enter()};\n"
    "  var bad=function(t){cmsg.textContent=t;cmsg.hidden=false;try{$('team').focus()}catch(e){}};\n"
    "  var b=el('button','primary','Iniziamo a giocare');b.type='button';\n"
    "  b.onclick=function(){var code=codeNorm($('team').value);$('team').value=code;\n"
    "    if(!code)return bad(" + J("Scrivete il codice ricevuto dal docente. Per giocare senza codice usate la prova libera.") + ");\n"
    "    if(!codeOk(code))return bad(" + J("Codice non valido: controllate lettere e numeri. Il codice ha la forma SIGLA-XXXXX, per esempio SEPSI1226-K7Q4M.") + ");\n"
    "    if(localGet().some(function(x){return x&&x.squadra===code}))return bad(" + J("Questo codice è già stato usato su questo dispositivo. Ogni squadra gioca una sola partita valutata: chiedete un nuovo codice al docente.") + ");\n"
    "    go(code)};\n"
    "  c.appendChild(b);\n"
    "  var fr=el('button',null," + J("Prova libera, senza codice") + ");fr.type='button';fr.id='freeBtn';fr.onclick=function(){go('')};c.appendChild(fr);\n"
    "  c.appendChild(el('p','muted'," + J("Nella prova libera il risultato resta su questo dispositivo e non viene inviato al docente.") + "));")

# ---------- fine partita ----------
rep("  remoteSave(rec).then(function(ok){sv.className='note '+(ok?'ok':'hint');sv.textContent=ok?",
    "  if(isFree(rec)){sv.className='note hint';sv.textContent=" + J("Prova libera: il risultato resta su questo dispositivo e non viene inviato al docente.") + "}else remoteSave(rec).then(function(ok){sv.className='note '+(ok?'ok':'hint');sv.textContent=ok?")

# ---------- cruscotto: generatore di codici ----------
GEN = (
    " var gen=el('details',null,'<summary>'+" + J("Genera i codici delle squadre") + "+'</summary>');\n"
    " gen.appendChild(el('p','muted'," + J("Un codice diverso per ogni squadra. Consegnate a ogni squadra il suo codice e tenete l'elenco: è l'unico collegamento tra codice e squadra.") + "));\n"
    " var gf=el('div','form','<label for=\"genSigla\">'+" + J("Sigla del corso (2–10 lettere o cifre)") + "+'<input type=\"text\" id=\"genSigla\" maxlength=\"10\" autocapitalize=\"characters\" spellcheck=\"false\" placeholder=\"'+" + J("es. SEPSI1226") + "+'\"></label><label for=\"genN\">'+" + J("Numero di squadre") + "+'<input type=\"number\" id=\"genN\" min=\"1\" max=\"60\" value=\"10\" inputmode=\"numeric\"></label>');gen.appendChild(gf);\n"
    " var gb=el('button','primary'," + J("Genera codici") + ");gb.type='button';gb.id='genBtn';gen.appendChild(gb);\n"
    " var gout=el('div','stack');gen.appendChild(gout);\n"
    " gb.onclick=function(){\n"
    "   var sig=codeNorm($('genSigla').value).replace(/-/g,'').slice(0,10),n=parseInt($('genN').value,10);\n"
    "   gout.innerHTML='';if(sig.length<2){gout.appendChild(el('p','note ko'," + J("Scrivete una sigla di almeno 2 lettere o cifre.") + "));return}\n"
    "   if(!(n>=1&&n<=60)){gout.appendChild(el('p','note ko'," + J("Il numero di squadre va da 1 a 60.") + "));return}\n"
    "   var old=[];try{old=JSON.parse(localStorage.getItem('ers_codes')||'[]')||[]}catch(e){}var used={};old.forEach(function(x){used[x.codice]=1});\n"
    "   var list=[];for(var i=0;i<n;i++)list.push({n:i+1,codice:codeNew(sig,used),corso:sig});\n"
    "   try{localStorage.setItem('ers_codes',JSON.stringify(old.concat(list.map(function(x){return {codice:x.codice,corso:sig,data:new Date().toISOString()}})).slice(-2000)))}catch(e){}\n"
    "   var t='<div class=\"tablebox\"><table class=\"res\" id=\"genTab\"><tr><th>'+" + J("Squadra") + "+'</th><th>'+" + J("Codice") + "+'</th></tr>';list.forEach(function(x){t+='<tr><td>'+x.n+'</td><td class=\"code\">'+x.codice+'</td></tr>'});gout.appendChild(el('div',null,t+'</table></div>'));\n"
    "   var csv='\\ufeff'+" + J("squadra") + "+';'+" + J("codice") + "+';'+" + J("corso") + "+'\\r\\n'+list.map(function(x){return x.n+';'+x.codice+';'+sig}).join('\\r\\n')+'\\r\\n';\n"
    "   var gr=el('div','row'),gd=el('button',null," + J("Scarica l'elenco (CSV)") + "),gc=el('button',null," + J("Copia l'elenco") + "),gbox=el('div','stack');gd.type=gc.type='button';\n"
    "   gd.onclick=function(){saveFile('codici-'+sig+'.csv',csv,gbox)};gc.onclick=function(){copyText(list.map(function(x){return x.n+'\\t'+x.codice}).join('\\n'),gc,gbox)};gr.appendChild(gd);gr.appendChild(gc);\n"
    "   if(CFG.endpoint){var gs=el('button','primary'," + J("Registra i codici sul server") + ");gs.type='button';gs.id='genReg';var gm=el('p','muted','');gm.setAttribute('aria-live','polite');\n"
    "     gs.onclick=function(){var k=$('supKey')?$('supKey').value.trim():pref('ers_key');if(!k){gm.textContent=" + J("Scrivete prima la chiave del supervisore.") + ";return}pref('ers_key',k);gs.disabled=true;gm.textContent=" + J("Invio in corso…") + ";\n"
    "       limitT(fetch(CFG.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify({azione:'codici',chiave:k,corso:sig,codici:list.map(function(x){return x.codice})})}),15000).then(function(r){return r.json()}).then(function(a){gs.disabled=false;gm.textContent=a&&a.ok?(" + J("Codici registrati sul server: ") + "+a.n+'.'):(a&&a.errore==='chiave'?" + J("Chiave non valida: codici non registrati.") + ":" + J("Registrazione non riuscita.") + ")},function(){gs.disabled=false;gm.textContent=" + J("Server non raggiungibile: codici non registrati.") + "})};\n"
    "     gr.appendChild(gs);gout.appendChild(gr);gout.appendChild(gm)}else gout.appendChild(gr);\n"
    "   gout.appendChild(gbox)};\n"
    " c.appendChild(gen);\n")
rep(" var dash=el('div','stack');c.appendChild(dash);",
    GEN + " var fbox=el('div','row');c.appendChild(fbox);var selC='';\n var dash=el('div','stack');c.appendChild(dash);")

# ---------- cruscotto: filtro per corso e colonna di controllo ----------
a = s.find("  function draw(){", s.find("function archive(){"))
b = s.find("\n  function load(){", a)
assert 0 < a < b
d = s[a:b]
d0 = d
d = d.replace("    dl.disabled=cp.disabled=!rows.length;\n    if(!rows.length){",
              "    dl.disabled=cp.disabled=!rows.length;\n"
              "    var cs={};rows.forEach(function(r){if(r.corso)cs[r.corso]=1});var cl=Object.keys(cs).sort();\n"
              "    if(cl.length>1){var o='<label for=\"fCorso\">'+" + J("Corso") + "+' <select id=\"fCorso\"><option value=\"\">'+" + J("Tutti i corsi") + "+'</option>';cl.forEach(function(k){o+='<option'+(k===selC?' selected':'')+' value=\"'+esc(k)+'\">'+esc(k)+'</option>'});fbox.innerHTML=o+'</select></label>';$('fCorso').onchange=function(){selC=this.value;draw()}}else{fbox.innerHTML='';selC=''}\n"
              "    var dup={};rows.forEach(function(r){if(r.squadra)dup[r.squadra]=(dup[r.squadra]||0)+1});\n"
              "    var ctrl=function(r){if(r.controllo)return r.controllo;if(!r.squadra||r.corso==='prova libera')return " + J("prova libera") + ";if(!codeOk(r.squadra))return " + J("codice non valido") + ";if(dup[r.squadra]>1)return " + J("codice ripetuto") + ";return ''};\n"
              "    var V=selC?rows.filter(function(r){return r.corso===selC}):rows;\n"
              "    if(!V.length){")
assert d != d0
for x, y in [("var N=rows.length,U=rows.filter(", "var N=V.length,U=V.filter("),
             (",T=rows.filter(", ",T=V.filter("),
             ("kp(Math.round(med(rows.map(", "kp(Math.round(med(V.map("),
             ("kp(fmt(Math.round(med(rows.map(", "kp(fmt(Math.round(med(V.map("),
             ("      rows.forEach(function(r){var e=r[k+'esito'];", "      V.forEach(function(r){var e=r[k+'esito'];"),
             ("    rows.forEach(function(r){var k=r.professione||'non indicata';", "    V.forEach(function(r){var k=r.professione||'non indicata';"),
             ("    rows.forEach(function(r,i){t+='<tr><td>'+esc(fmtDate(r.data_ora))", "    V.forEach(function(r,i){t+='<tr><td>'+esc(fmtDate(r.data_ora))"),
             ("      var r=rows[Number(b.getAttribute('data-i'))];b.disabled=true;", "      var r=V[Number(b.getAttribute('data-i'))];b.disabled=true;"),
             ("<th>Errori</th><th>Critici</th><th>Ultimo turno</th><th></th></tr>';", "<th>Errori</th><th>Critici</th><th>Ultimo turno</th><th>'+" + J("Controllo") + "+'</th><th></th></tr>';"),
             ("'</td><td>'+lastOf(r)+'</td><td><button type=\"button\" class=\"small ghost\" data-i=\"'+i+'\">Elimina</button></td></tr>'",
              "'</td><td>'+lastOf(r)+'</td><td class=\"ctl\">'+esc(ctrl(r))+'</td><td><button type=\"button\" class=\"small ghost\" data-i=\"'+i+'\">Elimina</button></td></tr>'"),
             ("      (remoteOK?remoteDel(r.id):Promise.resolve(true)).then(function(){localPut(localGet().filter(function(x){return x.id!==r.id}));load()})}});",
              "      (remoteOK?remoteDel(r.id):Promise.resolve(true)).then(function(ok){if(remoteOK&&!ok){b.disabled=false;b.textContent='Elimina';st.textContent=" + J("Le righe salvate sul server si eliminano dal foglio dei risultati.") + ";return}localPut(localGet().filter(function(x){return x.id!==r.id}));load()})}});")]:
    assert d.count(x) == 1, (d.count(x), x[:70])
    d = d.replace(x, y)
assert 'rows.' not in d.replace('rows.length', '').replace('rows.forEach(function(r){if(r.corso)', '').replace('rows.forEach(function(r){if(r.squadra)', '').replace('rows.filter(function(r){return r.corso===selC})', ''), [l for l in d.split('\n') if 'rows.' in l]
s = s[:a] + d + s[b:]

# messaggio di chiave errata e righe di prova libera non rinviate al server
rep("if(remoteOK)pend.forEach(function(r){chain=", "if(remoteOK)pend.filter(function(r){return !isFree(r)}).forEach(function(r){chain=")
rep("st.textContent=remoteOK?('Archivio del corso: '+ng+'.'",
    "st.textContent=CFG._err==='chiave'?(" + J("Chiave non valida: il server non ha restituito i risultati. Qui vedi solo quelli salvati su questo dispositivo") + "+' ('+ng+').'):remoteOK?('Archivio del corso: '+ng+'.'")

# stile
rep("@media print{.helpfab{display:none}}",
    "td.code{font-family:var(--mono);font-weight:600;letter-spacing:.04em}\ntd.ctl{color:var(--bad);font-weight:600}\n#team{font-family:var(--mono);letter-spacing:.04em;text-transform:uppercase}\n@media print{.helpfab{display:none}}")

open(P, 'w', encoding='utf8').write(s)
k = s.find('(function(){\n"use strict"')
print('ok', len(s))
