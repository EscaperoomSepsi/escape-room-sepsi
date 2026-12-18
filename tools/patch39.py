# patch39: gioco libero dal QR code, senza lezione ne' docente nei testi.
import json
IT=[("· lezione per infermieri ·","· gioco per infermieri ·"),
    ("Lezione ideata e realizzata dalla","Gioco ideato e realizzato dalla"),
    ("<summary>Guida per il docente</summary>","<summary>Guida e fonti</summary>"),
    ("uso in aula.","uso."),
    ("Copia la riga per il docente","Copia la riga dei risultati"),
    ("Copiate la riga qui sotto e inviatela al docente.","Se vi serve, copiate la riga qui sotto."),
    ("ricarica la pagina e riferisci al docente che cosa stavi facendo.","ricarica la pagina.")]
EN=[("· lesson for nurses ·","· game for nurses ·"),
    ("Lesson conceived and created by","Game conceived and created by"),
    ("Teacher's guide","Guide and sources"),
    ("before classroom use.","before use."),
    ("Copy the row for the teacher","Copy the results row"),
    ("Copy the line below and send it to your instructor.","If you need it, copy the line below."),
    ("reload the page and tell the teacher what you were doing.","reload the page.")]
p='src/index.html';s=open(p,encoding='utf8').read()
for a,b in IT:
    n=s.count(a);assert n>=1,a;s=s.replace(a,b);print(n,a)
open(p,'w',encoding='utf8').write(s)
mp='src/en/map.json';m=json.load(open(mp,encoding='utf8'));out={}
for k,v in m.items():
    for a,b in IT:k=k.replace(a,b)
    for a,b in EN:v=v.replace(a,b)
    out[k]=v
json.dump(out,open(mp,'w',encoding='utf8'),ensure_ascii=False,indent=1);print('map ok',len(out))
