# patch40: un solo pulsante di avvio (tolto "Gioca senza inviare i risultati");
# il gioco si ricarica da solo quando e' online una versione nuova, ma mai durante una partita o la demo.
import sys
def rep(p,a,b,n=1):
    s=open(p,encoding='utf8').read();c=s.count(a);assert c==n,(p,c,a[:80]);open(p,'w',encoding='utf8').write(s.replace(a,b))
P='src/index.html'
rep(P,"  var fr=el('button',null,'Gioca senza inviare i risultati');fr.type='button';fr.id='freeBtn';fr.onclick=function(){go('',true)};c.appendChild(fr);\n","")
rep(P,"var go=function(sigla,free){var pr=","var go=function(sigla,free){window.ERS_IN_GAME=true;var pr=")
rep(P,"function demo(){","function demo(){window.ERS_IN_GAME=true;")
B='tools/build_app.py'
rep(B,"\"navigator.serviceWorker.register('%ssw.js').catch(function(){})})}</script>\\n</body>\") % up",
      "\"var t0=Date.now(),had=!!navigator.serviceWorker.controller;\"\n"
      "          \"navigator.serviceWorker.addEventListener('controllerchange',function(){if(had&&!window.ERS_IN_GAME&&!window.ERS_RL&&Date.now()-t0<60000){window.ERS_RL=1;location.reload()}});\"\n"
      "          \"navigator.serviceWorker.register('%ssw.js').catch(function(){})})}</script>\\n</body>\") % up")
print('ok')
