# patch38: niente piu' corso. Si gioca solo dal QR code: tolta la sigla del corso.
import sys
p=sys.argv[1];s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:90]);s=s.replace(a,b)
rep("    +'<label for=\"corso\">'+'Sigla del corso (facoltativa)'+'<input type=\"text\" id=\"corso\" maxlength=\"10\" autocomplete=\"off\" autocapitalize=\"characters\" spellcheck=\"false\" placeholder=\"'+'es. SEPSI0127'+'\"></label>'\n","")
rep("  b.onclick=function(){var sg=codeNorm($('corso').value).replace(/-/g,'');$('corso').value=sg;\n"
    "    if(sg&&!/^[A-Z0-9]{2,10}$/.test(sg)){cmsg.textContent='La sigla del corso ha da 2 a 10 lettere o cifre. Se non avete una sigla, lasciate la casella vuota.';cmsg.hidden=false;try{$('corso').focus()}catch(e){}return}\n"
    "    go(sg,false)};",
    "  b.onclick=function(){go('',false)};")
rep("A fine partita invia solo punteggi, tempi ed errori, senza nome né orario, per statistiche sul corso. Poi su questo dispositivo non resta copia.",
    "A fine partita invia solo punteggi, tempi ed errori, senza nome né orario, per statistiche anonime. Poi su questo dispositivo non resta copia.")
rep("A fine partita invia una riga anonima, con la sola data e la sigla del corso se è stata scritta: esito,",
    "A fine partita invia una riga anonima, con la sola data: esito,")
open(p,'w',encoding='utf8').write(s);print('ok')
