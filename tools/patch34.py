# patch34: nome squadra/partecipante, modalità squadra/singolo, dichiarazione informativa
import sys
p=sys.argv[1];s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    assert c==n,(c,a[:80]);s=s.replace(a,b)
rep(".form label{display:flex;flex-direction:column;gap:4px;font-weight:600;font-size:.93rem}",
    ".form label{display:flex;flex-direction:column;gap:4px;font-weight:600;font-size:.93rem}\n.privacy{margin:12px 0;padding:10px 12px;border:1px solid var(--line,#d5dde3);border-radius:8px}.privacy .check{display:flex;flex-direction:row;align-items:flex-start;gap:10px;font-weight:600}.privacy .check input{width:22px;height:22px;flex:none;margin-top:1px}.privacy details,.privacy a{display:block;margin-top:6px;font-size:.92rem}")
rep("var TEXTCOL={demo_vista:1,","var TEXTCOL={nome:1,modalita:1,informativa:1,demo_vista:1,")
rep("COLS.push('demo_vista');","COLS.push('demo_vista','nome','modalita','informativa');")
rep("if(a.length<COLS.length){skipped++;return}","if(a.length<COLS.length-3){skipped++;return}")
rep("var r={};COLS.forEach(function(c,k){var v=String(a[k]).trim();","var r={};COLS.forEach(function(c,k){var v=String(a[k]==null?'':a[k]).trim();")
rep("team:'',prof:'',n:'',corso:'',","team:'',nome:'',modo:'',priv:'',prof:'',n:'',corso:'',")
rep("squadra:S.team||'',professione:S.prof||'non indicata',componenti:S.n||'',",
    "squadra:S.team||'',nome:S.team?(S.nome||''):'',modalita:S.modo||'',informativa:S.priv||'',professione:S.prof||'non indicata',componenti:S.n||'',")
# modulo iniziale
rep("""  var r=el('div','form','<label for="team">'+'Codice della squadra'+'<input type="text" id="team" maxlength="16" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="'+'es. SEPSI1226-K7Q4M'+'"></label>'
    +'<label for="prof">Professione del gruppo<select id="prof"><option value="non indicata">Scegli…</option><option>infermieri</option><option>medici</option><option>gruppo misto</option><option>altro</option></select></label>'
    +'<label for="ncomp">Numero di componenti<input type="number" id="ncomp" min="1" max="30" inputmode="numeric"></label>');
  c.appendChild(r);
  c.appendChild(el('p','muted','Ogni squadra usa il codice ricevuto dal docente, diverso per ogni squadra: niente nomi. L\\'elenco che collega codici e squadre resta al docente.'));""",
"""  var r=el('div','form','<label for="modo">'+'Come giocate'+'<select id="modo"><option value="squadra">'+'In squadra'+'</option><option value="singolo">'+'Da solo'+'</option></select></label>'
    +'<label for="nome"><span id="nomeLbl">'+'Nome della squadra'+'</span><input type="text" id="nome" maxlength="60" autocomplete="off"></label>'
    +'<label for="team">'+'Codice ricevuto dal docente'+'<input type="text" id="team" maxlength="16" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="'+'es. SEPSI1226-K7Q4M'+'"></label>'
    +'<label for="prof"><span id="profLbl">'+'Professione del gruppo'+'</span><select id="prof"></select></label>'
    +'<label for="ncomp" id="ncompBox">'+'Numero di componenti'+'<input type="number" id="ncomp" min="1" max="30" inputmode="numeric"></label>');
  c.appendChild(r);
  var PROFS=[['non indicata','Scegli…','Scegli…'],['infermieri','infermieri','infermiere/a'],['medici','medici','medico'],['gruppo misto','gruppo misto',''],['altro','altro','altro']];
  var syncModo=function(){var solo=$('modo').value==='singolo',sel=$('prof'),old=sel.value;
    $('nomeLbl').textContent=solo?'Nome e cognome':'Nome della squadra';
    $('profLbl').textContent=solo?'Professione':'Professione del gruppo';
    $('ncompBox').style.display=solo?'none':'';
    sel.innerHTML='';PROFS.forEach(function(o){var t=solo?o[2]:o[1];if(!t)return;var op=document.createElement('option');op.value=o[0];op.textContent=t;sel.appendChild(op)});
    sel.value=old;if(!sel.value||sel.value!==old)sel.value='non indicata'};
  var infUrl=/^https:\\/\\//.test(CFG.informativa||'')?CFG.informativa:'';
  var pv=el('div','privacy','<label class="check" for="privacy"><input type="checkbox" id="privacy"><span>'+'Dichiaro di aver letto l\\'informativa sul trattamento dei dati personali.'+'</span></label>'
    +(infUrl?'<a href="'+esc(infUrl)+'" target="_blank" rel="noopener">'+'Leggi l\\'informativa completa'+'</a>'
      :'<details><summary>'+'Leggi l\\'informativa'+'</summary><p>'+'Con il codice, il gioco invia al docente il nome che scrivete, il codice, la professione, il numero di componenti e i risultati della partita: punteggio, tempi ed errori per turno. Servono a valutare la preparazione e a migliorare il corso, e restano in un foglio di calcolo riservato al docente. Per l\\'informativa completa, con il titolare, i tempi di conservazione e i vostri diritti, chiedete al docente.'+'</p></details>'));
  c.appendChild(pv);
  c.appendChild(el('p','muted','Ogni squadra, o chi gioca da solo, usa il codice ricevuto dal docente, diverso per ciascuno. Nome, codice e risultati vengono inviati al docente.'));""")
rep("""  var go=function(code){var pr=$('prof').value,n=parseInt($('ncomp').value,10);reset();S.team=code;S.corso=code?code.split('-')[0]:'prova libera';S.prof=pr;S.n=(n>0&&n<=30)?n:'';hud.hidden=false;enter()};
  var bad=function(t){cmsg.textContent=t;cmsg.hidden=false;try{$('team').focus()}catch(e){}};""",
"""  var nomeVal=function(){return $('nome').value.replace(/[<>]/g,'').replace(/\\s+/g,' ').trim().slice(0,60)};
  var go=function(code){var pr=$('prof').value,n=parseInt($('ncomp').value,10),modo=$('modo').value,nm=nomeVal();reset();S.team=code;S.nome=nm;S.modo=modo;S.priv=code&&$('privacy').checked?'letta':'';S.corso=code?code.split('-')[0]:'prova libera';S.prof=pr;S.n=modo==='singolo'?1:((n>0&&n<=30)?n:'');hud.hidden=false;enter()};
  var bad=function(t,id){cmsg.textContent=t;cmsg.hidden=false;try{$(id||'team').focus()}catch(e){}};""")
rep("""    if(localGet().some(function(x){return x&&x.squadra===code}))return bad('Questo codice è già stato usato su questo dispositivo. Ogni squadra gioca una sola partita valutata: chiedete un nuovo codice al docente.');
    go(code)};""",
"""    if(localGet().some(function(x){return x&&x.squadra===code}))return bad('Questo codice è già stato usato su questo dispositivo. Ogni squadra gioca una sola partita valutata: chiedete un nuovo codice al docente.');
    if(nomeVal().length<2)return bad($('modo').value==='singolo'?'Scrivete nome e cognome.':'Scrivete il nome della squadra.','nome');
    if(!$('privacy').checked)return bad('Per giocare con il codice dichiarate di aver letto l\\'informativa.','privacy');
    go(code)};""")
rep("c.appendChild(el('p','muted',(S.team?'Squadra '+S.team.replace(/[<>&]/g,'')+' · ':'')+",
    "c.appendChild(el('p','muted',(S.team?(S.nome?esc(S.nome)+' · ':'')+'Codice '+S.team.replace(/[<>&]/g,'')+' · ':'')+")
rep("var txt='Escape Room Sepsi'+(S.team?' - squadra '+S.team:'')+",
    "var txt='Escape Room Sepsi'+(S.team?' - '+(S.nome?S.nome+' - ':'')+'codice '+S.team:'')+")
rep("<th>Squadra o utente</th><th>Professione</th>","<th>Codice</th><th>Nome</th><th>Professione</th>")
rep("+'</td><td>'+esc(r.squadra)+'</td><td>'+esc(r.professione)+","+'</td><td>'+esc(r.squadra)+'</td><td>'+esc(r.nome)+'</td><td>'+esc(r.professione)+")
rep("  try{$('corso').value=pref('ers_corso')}catch(e){}\n","")
open(p,'w',encoding='utf8').write(s);print('ok')

# poi: testi delle professioni con iniziale maiuscola, valori invariati (vedi PROFS)

# correzione: syncModo va chiamata dopo app.appendChild(c) (vedi src/index.html)
