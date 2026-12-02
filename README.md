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
python3 tests/play_app.py     # una partita completa con codice, errori voluti e download del CSV
python3 tests/test_codici.py  # codici, prova libera, generatore, invio al server di prova, controlli
```

`test_codici.py` vuole anche il server di prova:
`ERS_KEY=prova-123 python3 server-esempio/server.py 8770`.

## Codici delle squadre

Ogni squadra gioca con un codice diverso, generato dal supervisore nel cruscotto
(«Genera i codici delle squadre»), per esempio `SEPSI1226-K7Q4M`: sigla del corso, quattro caratteri
casuali e un carattere di controllo che riconosce gli errori di battitura.
Il collegamento tra codice e squadra resta solo nell'elenco del docente.
Senza codice si può giocare in **prova libera**: il risultato resta sul dispositivo e non viene inviato.

## A chi arrivano i risultati

In `sito/config.js` va scritto l'indirizzo dello script del Foglio Google (`docs/GOOGLE.md`).
A fine partita la riga parte da sola; se manca la rete viene rispedita alla successiva apertura.
Il supervisore apre «Archivio e cruscotto (supervisore)», scrive la chiave e vede tutte le partite:
chi arriva alla fine, punteggi, tempi, errori per turno, controlli sui codici, filtro per corso.
I dettagli sono in `docs/DATI.md`.

Senza indirizzo i risultati restano sui dispositivi: la squadra scarica il CSV o copia la riga,
il supervisore la incolla nel proprio cruscotto.

Prima di raccogliere risultati di persone vere vanno preparate l'informativa ai partecipanti
e la base giuridica del trattamento, anche se i codici non contengono nomi.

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
