# Escape Room Sepsi

Gioco didattico per imparare a riconoscere la sepsi e a organizzare la prima ora di assistenza.
Dieci turni, pazienti 3D da esaminare, metodo deduttivo. Per infermieri e medici in formazione.

Lezione ideata e realizzata dalla Dott.ssa Lilia Andriani. Collaboratrice: Giulia Nogara.
Consulente medico per la docenza: Dr. Riccardo Lucis. © 2026 Lilia Andriani.

> Il gioco è pensato per essere pubblico (GitHub Pages) e usato nei corsi ECM.
> La chiave del supervisore e i risultati **non** stanno in questo repository:
> stanno nel Foglio Google dell'account dedicato. Non scrivere mai la chiave in nessun file.

## Che cosa c'è

| Cartella | Contenuto |
| --- | --- |
| `src/index.html` | Il gioco in italiano. È l'unica sorgente: tutto il resto si costruisce da qui |
| `src/en/map.json` | Tabella di traduzione italiano → inglese |
| `src/en/allow.json` | Testi tecnici che non vanno tradotti |
| `tools/` | Strumenti di costruzione |
| `sito/` | L'app autonoma già costruita: italiano, inglese (`en/`), icone, funzionamento senza rete |
| `sito/config.js` | Dove inviare i risultati (vedi sotto) |
| `server-google/Code.gs` | Script per il Foglio Google che riceve i risultati (vedi `docs/GOOGLE.md`) |
| `server-esempio/` | Server di prova, per il proprio computer, che si comporta come lo script Google |
| `.github/workflows/pubblica.yml` | Pubblicazione su GitHub Pages, solo a mano |
| `tests/` | Prove automatiche |
| `docs/DATI.md` | Che cosa viene registrato e come arriva al supervisore |
| `docs/GOOGLE.md` | Passi per creare il Foglio Google che raccoglie i risultati |
| `docs/GITHUB.md` | Passi per caricare il progetto su GitHub e pubblicare il gioco |

## Provare l'app

Doppio clic su `sito/index.html`: si apre nel browser e funziona senza rete.

Per provarla come app installabile, da un terminale:

```sh
cd sito
python3 -m http.server 8765
```

e poi aprire `http://127.0.0.1:8765/` (inglese: `http://127.0.0.1:8765/en/`).

## Ricostruire dopo una modifica

Servono Node.js, Python 3 e la libreria Python `pillow`.

```sh
./build.sh
```

Lo script controlla che ogni testo abbia la traduzione inglese, costruisce la versione inglese
e rigenera la cartella `sito/`. Se manca una traduzione si ferma e dice quale.
Il file `sito/config.js` esistente viene conservato.

## Prove automatiche

Servono `playwright` per Python e il browser Chromium (`python3 -m playwright install chromium`).
Con l'app aperta su `http://127.0.0.1:8765/`:

```sh
python3 tests/test_app.py     # installabilità, caratteri, nessuna richiesta esterna, uso senza rete
python3 tests/play_app.py     # una partita completa, errori voluti, riepilogo e download del CSV
python3 tests/test_anonimo.py # partecipazione anonima, invio al server di prova, cancellazione dal dispositivo
```

`test_anonimo.py` vuole anche il server di prova, con un file dati vuoto:
`ERS_KEY=prova-123 python3 server-esempio/server.py 8770`.

## Partecipazione anonima

Si entra solo inquadrando il QR code, senza corso e senza registrazione. L'app non chiede nomi né codici:
a ogni partita estrae un nome di squadra a caso (per esempio «Airone 47»), che resta solo sullo schermo.

A fine partita la squadra vede un riepilogo con percentuali, traguardi e domande da ripassare:
non viene inviato e sparisce quando si chiude la pagina.

## Dove vanno i risultati

In `sito/config.js` c'è l'indirizzo dello script del Foglio Google (`docs/GOOGLE.md`).
A fine partita parte una riga anonima: data senza orario, professione,
esito, punti, tempo, pause, errori turno per turno e, per ogni domanda, giusta o sbagliata al primo
tentativo. Appena il Foglio conferma, il dispositivo cancella la sua copia; se manca la rete la riga
resta finché non riesce a partire.

Il cruscotto («Archivio e cruscotto (supervisore)», con la chiave) mostra solo dati aggregati.
Il CSV con una riga per partita si scarica dal cruscotto per le analisi statistiche.
I dettagli sono in `docs/DATI.md`.

## Stato dei contenuti

- I turni 7, 9 e 10 sono fuori punteggio e in attesa di validazione clinica.
- La tabella NEWS2 e il promemoria «NEWS2 e sepsi» vanno controllati dall'autrice sulla scheda
  ufficiale del Royal College of Physicians.
- Emocolture: il gioco segue l'istruzione aziendale (stesso accesso venoso); la scelta
  «braccio diverso» è in attesa di decisione.
- Il gioco è materiale didattico: non sostituisce i protocolli aziendali né la prescrizione medica.
  I casi clinici sono di fantasia.

## Diritti e componenti di terzi

Nel gioco è dichiarata la licenza CC BY 4.0. Se il gioco verrà venduto o concesso in licenza,
la scelta va rivista prima di distribuirlo.

Componenti di terzi: three.js (MIT), caratteri IBM Plex Sans e IBM Plex Mono (SIL OFL 1.1),
modelli umani MakeHuman (CC0). Le licenze sono in `sito/licenze/`.
