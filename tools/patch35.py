# patch35: riquadro «Novità delle linee guida 2026» nel pannello NEWS2 e sepsi; certezza nel turno 1
import sys
p=sys.argv[1];s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:70]);s=s.replace(a,b)
rep(""" var nt=newsTable();nt.open=true;h.appendChild(nt);""",
""" var nv=el('div','novita');nv.appendChild(el('h3',null,'Novità delle linee guida 2026'));nv.appendChild(el('div',null,'<ul><li><b>Screening:</b> nei pazienti ricoverati si usano NEWS, NEWS2, MEWS o SIRS, non il qSOFA come unico strumento (raccomandazione forte, certezza moderata). Il qSOFA da solo non basta a escludere una sepsi.</li><li><b>Antibiotico:</b> il prima possibile, idealmente entro 1 ora, nello shock settico e nella sepsi probabile o certa. Se la sepsi è solo possibile: valutazione rapida e, se l\\'infezione resta probabile, antibiotico entro 3 ore.</li><li><b>Liquidi:</b> almeno 30 mL/kg di cristalloidi nelle prime 3 ore (suggerimento, certezza bassa), sul peso aggiustato o ideale se il BMI supera 30.</li><li><b>Emocolture:</b> il prima possibile e, se non ritarda la terapia, prima dell\\'antibiotico.</li></ul>'));h.appendChild(nv);
 var nt=newsTable();nt.open=true;h.appendChild(nt);""")
rep("Le linee guida Surviving Sepsis Campaign 2026 raccomandano NEWS, NEWS2, MEWS o SIRS al posto del qSOFA come unico strumento di screening nei ricoverati (raccomandazione forte).",
    "Novità delle linee guida Surviving Sepsis Campaign 2026: nei ricoverati si usano NEWS, NEWS2, MEWS o SIRS al posto del qSOFA come unico strumento di screening (raccomandazione forte, certezza moderata).")
rep(".privacy{","\n.novita{margin:10px 0 14px;padding:10px 14px;border:1px solid #9cc3da;background:#eef6fb;border-radius:8px}.novita h3{margin-top:2px}\n.privacy{")
open(p,'w',encoding='utf8').write(s);print('ok')
