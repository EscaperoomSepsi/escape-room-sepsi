# patch36: partecipazione anonima.
# - niente nome, niente codici del docente, niente casella dell'informativa
# - nome della squadra estratto a caso, solo sullo schermo
# - sigla del corso facoltativa
# - riga anonima per partita: solo data, pause, ripetuta, risposte per domanda (prima prova)
# - il dispositivo cancella la riga appena il server conferma
# - cruscotto: solo dati aggregati, tabella per domanda, professione mostrata da 3 partite in su
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:90])
    s = s.replace(a, b)


def cut(a, b, new):
    """sostituisce da a (compreso) fino a b (escluso)"""
    global s
    i = s.find(a)
    assert i >= 0 and s.count(a) == 1, a[:80]
    j = s.find(b, i)
    assert j > i, b[:80]
    s = s[:i] + new + s[j:]


# ---------- colonne ----------
rep("var COLS=['id','data_ora','corso','variante','squadra','professione',",
    "var COLS=['id','data_ora','corso','variante','professione',")
rep("COLS.push('demo_vista','nome','modalita','informativa');",
    "COLS.push('demo_vista','modalita','ripetuta','pause_n','pause_s');")
rep("var TEXTCOL={nome:1,modalita:1,informativa:1,demo_vista:1,",
    "var TEXTCOL={ripetuta:1,modalita:1,demo_vista:1,")
rep("function rowLine(r){return COLS.map(function(c){return cell(safeTxt(c,r[c]))}).join(';')}\n"
    "function toCSV(rows){return '\ufeff'+COLS.join(';')+'\\r\\n'+rows.map(rowLine).join('\\r\\n')+'\\r\\n'}",
    "function qKeys(rows){var m={};rows.forEach(function(r){Object.keys(r||{}).forEach(function(k){if(/^q\\d+_[a-z0-9]+$/.test(k))m[k]=1})});"
    "return Object.keys(m).sort(function(a,b){var x=parseInt(a.slice(1),10),y=parseInt(b.slice(1),10);return x-y||(a<b?-1:1)})}\n"
    "function colsFor(rows){return COLS.concat(qKeys(rows))}\n"
    "function rowLine(r,H){return (H||COLS).map(function(c){return cell(safeTxt(c,r[c]))}).join(';')}\n"
    "function toCSV(rows){var H=colsFor(rows);return '\ufeff'+H.join(';')+'\\r\\n'+rows.map(function(r){return rowLine(r,H)}).join('\\r\\n')+'\\r\\n'}")
# importazione: se c'e' la riga di intestazione, si usano le sue colonne
rep("  lines.forEach(function(a){\n    if(a[0].trim()==='id')return;\n    if(a.length<COLS.length-3){skipped++;return}\n    var r={};COLS.forEach(function(c,k){",
    "  var HD=null;\n  lines.forEach(function(a){\n    if(a[0].trim()==='id'){HD=a.map(function(x){return String(x).trim()});return}\n    var CC=HD||COLS;if(!HD&&a.length<COLS.length-8){skipped++;return}\n    var r={};CC.forEach(function(c,k){")

# ---------- invio: dopo la conferma il dispositivo cancella la riga ----------
rep("function epSave(rec){if(!CFG.endpoint)return Promise.resolve(false);try{return limitT(fetch(CFG.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(rec)}),10000).then(function(r){var ok=!!(r&&r.ok);if(ok)sentAdd(rec.id);return ok},function(){return false})}catch(e){return Promise.resolve(false)}}",
    "function epSave(rec){if(!CFG.endpoint)return Promise.resolve(false);try{return limitT(fetch(CFG.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(rec)}),10000).then(function(r){if(!(r&&r.ok))return false;return r.json().then(function(a){return !(a&&a.ok===false)},function(){return true})},function(){return false}).then(function(ok){if(ok)localDrop(rec.id);return ok})}catch(e){return Promise.resolve(false)}}\n"
    "function localDrop(id){localPut(localGet().filter(function(x){return x&&x.id!==id}))}\n"
    "function doneGet(){try{return JSON.parse(localStorage.getItem('ers_fatte')||'{}')||{}}catch(e){return {}}}\n"
    "function doneAdd(k){try{var m=doneGet();m[k]=(m[k]||0)+1;localStorage.setItem('ers_fatte',JSON.stringify(m))}catch(e){}}\n"
    "var ALIAS=['Airone','Volpe','Lince','Falco','Gabbiano','Tasso','Riccio','Cervo','Lupo','Gufo','Picchio','Delfino','Lontra','Camoscio','Stambecco','Marmotta','Aquila','Rondine','Cigno','Fenicottero','Pettirosso','Scoiattolo','Castoro','Tartaruga'];\n"
    "function aliasNew(){return ALIAS[Math.floor(Math.random()*ALIAS.length)]+' '+(10+Math.floor(Math.random()*90))}")
rep("function isFree(r){return !r||!r.squadra||r.corso==='prova libera'}",
    "function isFree(r){return !r||r.corso==='prova libera'}")

# ---------- stato, pause, risposte per domanda ----------
rep("hint:false,team:'',nome:'',modo:'',priv:'',prof:'',n:'',corso:'',",
    "hint:false,alias:'',modo:'',prof:'',n:'',corso:'',q:{},pauseN:0,pauseS:0,")
rep("setInterval(function(){\n  if(S.over||S.hold||S.paused||hud.hidden||ROOMS[S.room].bonus)return;",
    "setInterval(function(){\n  if(S.paused&&!S.over&&!S.hold&&!hud.hidden)S.pauseS=(S.pauseS||0)+1;\n  if(S.over||S.hold||S.paused||hud.hidden||ROOMS[S.room].bonus)return;")
rep("$('pauseBtn').onclick=function(){S.paused=!S.paused;hudDraw()};",
    "$('pauseBtn').onclick=function(){S.paused=!S.paused;if(S.paused)S.pauseN=(S.pauseN||0)+1;hudDraw()};")
rep("var ok=true,crit=false;comps.forEach(function(c){var r=c.check();if(!r.ok)ok=false;if(r.crit)crit=true});\n    return {ok:ok,crit:crit,critMsg:critMsg,msg:'Le voci evidenziate non vanno.'};",
    "var ok=true,crit=false,det=[];comps.forEach(function(c){var r=c.check();if(!r.ok)ok=false;if(r.crit)crit=true;"
    "var qi=String(c.el.id||((c.el.querySelector&&c.el.querySelector('input,select'))||{}).id||'').toLowerCase().replace(/[^a-z0-9]/g,'');if(qi)det.push([qi,r.ok?1:0])});\n"
    "    return {ok:ok,crit:crit,critMsg:critMsg,det:det,msg:'Le voci evidenziate non vanno.'};")
rep("    var res=check();\n    if(res.ok){close(true,c,row)}",
    "    var res=check();\n    if(res&&res.det&&!res.soft)res.det.forEach(function(d){var k='q'+(S.room+1)+'_'+d[0];if(!(k in S.q))S.q[k]=d[1]});\n    if(res.ok){close(true,c,row)}")

# ---------- riga della partita ----------
rep("id:'g'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),data_ora:new Date().toISOString(),corso:S.corso||'',squadra:S.team||'',nome:S.team?(S.nome||''):'',modalita:S.modo||'',informativa:S.priv||'',professione:S.prof||'non indicata',componenti:S.n||'',",
    "id:'g'+Math.random().toString(36).slice(2,10)+Math.random().toString(36).slice(2,8),data_ora:(function(d){var z=function(n){return (n<10?'0':'')+n};return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate())})(new Date()),corso:S.corso||'',modalita:S.modo||'',professione:S.prof||'non indicata',componenti:S.n||'',ripetuta:doneGet()[S.corso||'-']?'si':'no',pause_n:S.pauseN||0,pause_s:S.pauseS||0,")
rep("  rec.errori_totali=errs;rec.errori_critici=crits;rec.indizi_totali=hints;rec.stanze_al_primo_tentativo=first;\n  return rec;",
    "  rec.errori_totali=errs;rec.errori_critici=crits;rec.indizi_totali=hints;rec.stanze_al_primo_tentativo=first;\n  Object.keys(S.q||{}).forEach(function(k){rec[k]=S.q[k]});\n  return rec;")

# ---------- turno 1: il nome estratto ----------
rep("  c.appendChild(el('p',null,val(R.intro)));\n  var box=el('div','stack');c.appendChild(box);",
    "  if(S.room===0&&S.alias)c.appendChild(el('p','note hint','Il vostro nome per questa partita: <b>'+esc(S.alias)+'</b>. È estratto a caso e non viene inviato.'));\n"
    "  c.appendChild(el('p',null,val(R.intro)));\n  var box=el('div','stack');c.appendChild(box);")

# ---------- schermata finale ----------
rep("c.appendChild(el('p','muted',(S.team?(S.nome?esc(S.nome)+' · ':'')+'Codice '+S.team.replace(/[<>&]/g,'')+' · ':'')+",
    "c.appendChild(el('p','muted',(S.alias?'<b>'+esc(S.alias)+'</b> · ':'')+")
rep("var txt='Escape Room Sepsi'+(S.team?' - '+(S.nome?S.nome+' - ':'')+'codice '+S.team:'')+",
    "var txt='Escape Room Sepsi'+(S.alias?' - '+S.alias:'')+")
rep("  var rec=buildRecord(escaped,max,medal,used),loc=localGet();loc.push(rec);localPut(loc);",
    "  var rec=buildRecord(escaped,max,medal,used),loc=localGet();if(!isFree(rec)){loc.push(rec);localPut(loc)}")
rep("  crow.appendChild(ccp);crow.appendChild(cdl);c.appendChild(crow);c.appendChild(csvBox);",
    "  ccp.onclick=function(){var H=colsFor([rec]);copyText(H.join(';')+'\\n'+rowLine(rec,H),ccp,csvBox)};\n"
    "  if(isFree(rec)||!CFG.endpoint){crow.appendChild(ccp);crow.appendChild(cdl);c.appendChild(crow)}c.appendChild(csvBox);")
rep("if(isFree(rec)){sv.className='note hint';sv.textContent='Prova libera: il risultato resta su questo dispositivo e non viene inviato al docente.'}else remoteSave(rec).then(function(ok){sv.className='note '+(ok?'ok':'hint');sv.textContent=ok?'Risultato salvato nell\\'archivio del corso.':'Risultato salvato su questo dispositivo. Per l\\'archivio del corso copiate la riga qui sotto e inviatela al docente.'});",
    "if(isFree(rec)){sv.className='note hint';sv.textContent='Partita senza invio: i risultati non vengono inviati e non restano salvati.'}"
    "else if(!CFG.endpoint){sv.className='note hint';sv.textContent='Risultato salvato su questo dispositivo. Copiate la riga qui sotto e inviatela al docente.'}"
    "else remoteSave(rec).then(function(ok){if(ok)doneAdd(rec.corso||'-');sv.className='note '+(ok?'ok':'hint');sv.textContent=ok?'Risultati anonimi inviati. Su questo dispositivo non ne resta copia.':'Invio non riuscito: i risultati restano su questo dispositivo e partono da soli quando torna la rete, poi vengono cancellati.'});")

# ---------- scheda iniziale ----------
cut("  var r=el('div','form','<label for=\"modo\">",
    "  var ar=el('button','ghost','Archivio e cruscotto (supervisore)');",
    "  var r=el('div','form','<label for=\"modo\">'+'Come giocate'+'<select id=\"modo\"><option value=\"squadra\">'+'In squadra'+'</option><option value=\"singolo\">'+'Da solo'+'</option></select></label>'\n"
    "    +'<label for=\"corso\">'+'Sigla del corso (facoltativa)'+'<input type=\"text\" id=\"corso\" maxlength=\"10\" autocomplete=\"off\" autocapitalize=\"characters\" spellcheck=\"false\" placeholder=\"'+'es. SEPSI0127'+'\"></label>'\n"
    "    +'<label for=\"prof\"><span id=\"profLbl\">'+'Professione del gruppo'+'</span><select id=\"prof\"></select></label>'\n"
    "    +'<label for=\"ncomp\" id=\"ncompBox\">'+'Numero di componenti'+'<input type=\"number\" id=\"ncomp\" min=\"1\" max=\"30\" inputmode=\"numeric\"></label>');\n"
    "  c.appendChild(r);\n"
    "  var PROFS=[['non indicata','Scegli…','Scegli…'],['infermieri','Infermieri','Infermiere/a'],['medici','Medici','Medico'],['gruppo misto','Gruppo misto',''],['altro','Altro','Altro']];\n"
    "  var syncModo=function(){var solo=$('modo').value==='singolo',sel=$('prof'),old=sel.value;\n"
    "    $('profLbl').textContent=solo?'Professione':'Professione del gruppo';\n"
    "    $('ncompBox').style.display=solo?'none':'';\n"
    "    sel.innerHTML='';PROFS.forEach(function(o){var t=solo?o[2]:o[1];if(!t)return;var op=document.createElement('option');op.value=o[0];op.textContent=t;sel.appendChild(op)});\n"
    "    sel.value=old;if(!sel.value||sel.value!==old)sel.value='non indicata'};\n"
    "  c.appendChild(el('p','note hint','<b>Partecipazione anonima.</b> '+'L\\'app non chiede nomi: a ogni partita estrae un nome di squadra a caso, che resta su questo schermo. A fine partita invia solo punteggi, tempi ed errori, senza nome né orario, per statistiche sul corso. Poi su questo dispositivo non resta copia.'));\n"
    "  var cmsg=el('p','note ko');cmsg.hidden=true;cmsg.id='codeMsg';cmsg.setAttribute('aria-live','polite');c.appendChild(cmsg);\n"
    "  var go=function(sigla,free){var pr=$('prof').value,n=parseInt($('ncomp').value,10),modo=$('modo').value;reset();S.alias=aliasNew();S.modo=modo;S.corso=free?'prova libera':sigla;S.prof=pr;S.n=modo==='singolo'?1:((n>0&&n<=30)?n:'');hud.hidden=false;enter()};\n"
    "  var b=el('button','primary','Iniziamo a giocare');b.type='button';\n"
    "  b.onclick=function(){var sg=codeNorm($('corso').value).replace(/-/g,'');$('corso').value=sg;\n"
    "    if(sg&&!/^[A-Z0-9]{2,10}$/.test(sg)){cmsg.textContent='La sigla del corso ha da 2 a 10 lettere o cifre. Se non avete una sigla, lasciate la casella vuota.';cmsg.hidden=false;try{$('corso').focus()}catch(e){}return}\n"
    "    go(sg,false)};\n"
    "  c.appendChild(b);\n"
    "  var fr=el('button',null,'Gioca senza inviare i risultati');fr.type='button';fr.id='freeBtn';fr.onclick=function(){go('',true)};c.appendChild(fr);\n")
rep("  app.appendChild(c);\n  $('modo').onchange=syncModo;syncModo();",
    "  app.appendChild(c);\n  $('modo').onchange=syncModo;syncModo();")

# ---------- guida per il docente ----------
rep("<p><b>Risultati e CSV.</b> Alla fine di ogni partita il risultato del gruppo viene salvato. Se il dispositivo è collegato con l\\'account del docente finisce direttamente nell\\'archivio del corso; altrimenti resta sul dispositivo e il gruppo copia la riga CSV dalla schermata finale e la invia al docente, che la incolla in «Archivio dei risultati». Dall\\'archivio si scarica un unico file CSV con una riga per gruppo: professione, esito, punti, tempo, errori e indizi turno per turno.</p>",
    "<p><b>Risultati anonimi.</b> Non si chiedono nomi né codici: a ogni partita l\\'app estrae un nome di squadra a caso, che resta sullo schermo. A fine partita invia una riga anonima, con la sola data e la sigla del corso se è stata scritta: esito, punti, tempo, pause, errori turno per turno e risposta giusta o sbagliata al primo tentativo per ogni domanda. Nel foglio la riga finisce in una posizione a caso, così l\\'ordine di arrivo non dice chi ha finito quando. Il dispositivo cancella la sua copia appena il foglio conferma. Nel cruscotto si vedono solo dati aggregati; dal cruscotto si scarica il CSV con una riga per partita, per le analisi statistiche.</p>")

# ---------- cruscotto ----------
cut(" var gen=el('details',null,'<summary>'+'Genera i codici delle squadre'+'</summary>');",
    " var fbox=el('div','row');c.appendChild(fbox);var selC='';", "")
rep("    var dup={};rows.forEach(function(r){if(r.squadra)dup[r.squadra]=(dup[r.squadra]||0)+1});\n"
    "    var ctrl=function(r){if(r.controllo)return r.controllo;if(!r.squadra||r.corso==='prova libera')return 'prova libera';if(!codeOk(r.squadra))return 'codice non valido';if(dup[r.squadra]>1)return 'codice ripetuto';return ''};\n", "")
rep("    order.forEach(function(k){var x=g[k];h+='<tr><td>'+esc(k)+'</td><td>'+x.n+'</td><td>'+Math.round(x.p/x.n)+'</td><td>'+x.u+' su '+x.n+'</td><td>'+(x.f/x.n).toFixed(1).replace('.',',')+' su '+SCORED+'</td></tr>'});",
    "    order.forEach(function(k){var x=g[k];h+=x.n<3?'<tr><td>'+esc(k)+'</td><td>'+x.n+'</td><td colspan=\"3\" class=\"muted\">'+'Meno di 3 partite: non mostrato, per non rendere riconoscibili le squadre.'+'</td></tr>':'<tr><td>'+esc(k)+'</td><td>'+x.n+'</td><td>'+Math.round(x.p/x.n)+'</td><td>'+x.u+' su '+x.n+'</td><td>'+(x.f/x.n).toFixed(1).replace('.',',')+' su '+SCORED+'</td></tr>'});")
cut("    var t='<table class=\"res\"><tr><th>Data</th><th>Corso</th><th>Codice</th>",
    "  function load(){",
    "    var QL=qLabels(),qk=qKeys(V),qt='<h3>'+'Domanda per domanda'+'</h3><p class=\"muted\">'+'Risposta al primo tentativo. Le domande scritte, non le prove a scelta libera come l\\'ordine SBAR o il codice della porta.'+'</p><table class=\"res errs\" id=\"qTab\"><tr><th>'+'Turno'+'</th><th>'+'Domanda'+'</th><th>'+'Risposte'+'</th><th>'+'Sbagliate al 1° tentativo'+'</th></tr>';\n"
    "    var qs=qk.map(function(k){var n=0,w=0;V.forEach(function(r){var x=r[k];if(x===''||x==null)return;n++;if(Number(x)===0)w++});return {k:k,t:parseInt(k.slice(1),10),n:n,w:w,p:n?w/n:0}}).filter(function(o){return o.n});\n"
    "    qs.sort(function(a,b){return b.p-a.p||a.t-b.t});\n"
    "    qs.forEach(function(o){qt+='<tr><td>'+o.t+'</td><td>'+esc(QL[o.k]||o.k.replace(/^q\\d+_/,''))+'</td><td>'+o.n+'</td><td><span class=\"ebar\"><i style=\"width:'+Math.round(o.p*100)+'%\"></i></span>'+Math.round(o.p*100)+'%</td></tr>'});\n"
    "    tb.innerHTML=qs.length?qt+'</table>':'';\n"
    "  }\n")
rep("var ng=rows.length+(rows.length===1?' gruppo':' gruppi');",
    "var ng=rows.length+(rows.length===1?' partita':' partite');")
rep("remoteOK?('Archivio del corso: '+ng+'.'", "remoteOK?('Partite ricevute: '+ng+'.'")
# etichette delle domande, lette dal codice dei turni
rep("function fmtDate(iso){",
    "function qLabels(){var m={};ROOMS.forEach(function(R,i){var src='';try{src=String(R.render)}catch(e){}"
    "var re=/c(?:Choice|Multi|Num|Dial)\\('([^']+)',\\s*'((?:[^'\\\\]|\\\\.)*)'/g,x;"
    "while((x=re.exec(src)))m['q'+(i+1)+'_'+x[1].toLowerCase().replace(/[^a-z0-9]/g,'')]=x[2].replace(/\\\\'/g,\"'\").replace(/<[^>]+>/g,'')});return m}\n"
    "function fmtDate(iso){")

open(p, 'w', encoding='utf8').write(s)
print('ok')

# poi: stile #team rinominato #corso (campo della sigla del corso)
# poi: aggancio per le prove automatiche, attivo solo con ?prova=1 nell'indirizzo

# patch37 (stesso giro): riepilogo didattico a fine partita, solo sullo schermo della squadra
def patch37(s):
    a = "  c.appendChild(el('div',null,t+'</table></div>'));\n  c.appendChild(el('div','note ok','<b>Dieci cose da portare in reparto</b>"
    assert s.count(a) == 1
    b = ("  c.appendChild(el('div',null,t+'</table></div>'));\n"
         "  (function(){var QL=qLabels(),ks=Object.keys(S.q||{}),giuste=ks.filter(function(k){return S.q[k]===1}).length;\n"
         "    var first=0,crit=0,hints=0,shown=[];ROOMS.forEach(function(R,i){var r=S.results[i];if(!r)return;if(r.solved&&r.fails===0&&R.scored!==false)first++;crit+=r.crits||0;if(r.hint)hints++;if(!r.solved&&!r.open)shown.push((i+1)+'. '+R.name)});\n"
         "    var bar=function(lab,v,txt){v=Math.max(0,Math.min(1,v));return '<div class=\"traguardo\"><span>'+lab+'</span><span class=\"ebar\"><i style=\"width:'+Math.round(v*100)+'%\"></i></span><b>'+txt+'</b></div>'};\n"
         "    var h='<h3>'+'Il vostro riepilogo'+'</h3><p class=\"muted\">'+'Solo per voi: non viene inviato e sparisce quando chiudete la pagina.'+'</p>';\n"
         "    h+=bar('Punti sul massimo',S.score/max,Math.round(S.score/max*100)+'%');\n"
         "    h+=bar('Turni risolti al primo tentativo',first/SCORED,first+' su '+SCORED);\n"
         "    if(ks.length)h+=bar('Domande giuste al primo tentativo',giuste/ks.length,giuste+' su '+ks.length);\n"
         "    h+=bar('Stabilità finale del paziente',Math.max(0,S.stab)/100,Math.max(0,S.stab)+'%');\n"
         "    h+=bar('Tempo usato sui 30 minuti',used/TOTAL_TIME,Math.round(used/TOTAL_TIME*100)+'%');\n"
         "    var tg=[[escaped,'Bruno è uscito dall\\'ospedale'],[first>=Math.ceil(SCORED/2),'Metà dei turni risolti al primo tentativo'],[ks.length&&giuste/ks.length>=.8,'Almeno l\\'80% delle domande giuste al primo tentativo'],[crit===0,'Nessun errore critico'],[hints===0,'Nessun indizio usato'],[S.stab>=60,'Paziente stabile sopra il 60%']];\n"
         "    h+='<ul class=\"plain traguardi\">'+tg.map(function(x){return '<li class=\"'+(x[0]?'si':'no')+'\"><span aria-hidden=\"true\">'+(x[0]?'✓':'○')+'</span> '+x[1]+(x[0]?'':' <span class=\"muted\">'+'(non ancora)'+'</span>')+'</li>'}).join('')+'</ul>';\n"
         "    var sb=ks.filter(function(k){return S.q[k]===0}).sort(function(a,b){return parseInt(a.slice(1),10)-parseInt(b.slice(1),10)});\n"
         "    h+='<h4>'+'Da ripassare'+'</h4>';\n"
         "    if(!sb.length&&!shown.length)h+='<p>'+'Nessuna domanda sbagliata al primo tentativo.'+'</p>';\n"
         "    else{h+='<ul class=\"plain\">';sb.forEach(function(k){h+='<li>'+'Turno '+parseInt(k.slice(1),10)+': '+esc(QL[k]||k.replace(/^q\\d+_/,''))+'</li>'});shown.forEach(function(n){h+='<li>'+'Soluzione mostrata: turno '+esc(n)+'</li>'});h+='</ul>'}\n"
         "    var box=el('div','riepilogo',h);box.id='riepilogo';c.appendChild(box)})();\n"
         "  c.appendChild(el('div','note ok','<b>Dieci cose da portare in reparto</b>")
    s = s.replace(a, b)
    a = "\n.novita{"
    assert s.count(a) == 1
    s = s.replace(a, "\n.riepilogo{margin:14px 0;padding:12px 14px;border:1px solid #c9d6de;border-radius:10px;background:#f7fafc}.riepilogo h3{margin-top:0}.traguardo{display:grid;grid-template-columns:minmax(0,1fr) 90px 72px;gap:8px;align-items:center;margin:6px 0;font-size:.95rem}.traguardo .ebar{width:90px}.traguardo b{text-align:right;font-family:var(--mono)}.traguardi li.si span{color:#1f7a3d;font-weight:700}.traguardi li.no{color:#555}\n.novita{")
    return s


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == '37':
    s = open(p, encoding='utf8').read()
    open(p, 'w', encoding='utf8').write(patch37(s))
    print('patch37 ok')
# poi: barre del riepilogo in blu e lista dei traguardi senza punti elenco
