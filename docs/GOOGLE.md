# Raccogliere i risultati in un Foglio Google

I risultati arrivano in un Foglio Google di un account creato apposta, separato da quello
dell'azienda e da quello personale. Il collegamento lo fa un piccolo script (Apps Script)
che sta dentro il Foglio.

Tempo richiesto: circa 20 minuti, da computer.

## Passo 1 — L'account dedicato

1. Creare un nuovo account Google, per esempio dedicato al corso.
2. Attivare la verifica in due passaggi sull'account.
3. Annotare la password in un luogo sicuro: chi ha l'account vede tutti i risultati.

## Passo 2 — Il Foglio

1. Con l'account dedicato aprire Google Drive, creare una cartella «Escape Room Sepsi».
2. Dentro la cartella: **Nuovo → Fogli Google**. Nome: «Escape Room Sepsi – risultati».
3. Non serve creare colonne: le crea lo script al primo risultato.

## Passo 3 — Lo script

1. Nel Foglio: **Estensioni → Apps Script**.
2. Cancellare il testo che c'è nell'editor e incollare tutto il contenuto di `server-google/Code.gs`.
3. Salvare (icona del dischetto). Nome del progetto: «Escape Room Sepsi».

## Passo 4 — La chiave del supervisore

La chiave serve a leggere i risultati dal cruscotto e a registrare i codici.

1. Nell'editor: **Impostazioni progetto** (ingranaggio a sinistra).
2. In fondo: **Proprietà script → Aggiungi proprietà script**.
3. Proprietà: `CHIAVE`. Valore: una frase lunga, almeno 20 caratteri, non usata altrove.
4. **Salva proprietà script**.

La chiave non va scritta nel codice né nel repository: chi la conosce legge tutti i risultati.

## Passo 5 — Prova dall'editor

1. Tornare all'editor, scegliere la funzione `provaScrittura` nel menu in alto, premere **Esegui**.
2. Google chiede le autorizzazioni: scegliere l'account dedicato.
   Compare l'avviso che l'app non è verificata da Google, perché lo script è suo e non pubblicato
   sul mercato di Google: **Avanzate → Vai a Escape Room Sepsi (non sicuro) → Consenti**.
3. Nel Foglio compare la scheda «Risultati» con una riga di prova. Si può cancellare.

## Passo 6 — Pubblicare lo script come applicazione web

1. In alto a destra: **Esegui il deployment → Nuovo deployment**.
2. Ingranaggio accanto a «Seleziona tipo»: **Applicazione web**.
3. Descrizione: «Raccolta risultati».
4. **Esegui come**: «Me» (l'account dedicato).
5. **Chi ha accesso**: «Chiunque». Serve perché il gioco, dai telefoni dei partecipanti,
   possa inviare i risultati senza accedere a Google. Leggere i risultati richiede comunque la chiave.
6. **Esegui il deployment** e copiare l'**URL dell'applicazione web**: finisce con `/exec`.

## Passo 7 — Collegare il gioco

Nel repository, aprire `sito/config.js` e scrivere l'URL tra gli apici:

```js
window.ERS_CONFIG = {
  endpoint: 'https://script.google.com/macros/s/.../exec'
};
```

Su GitHub si può modificare direttamente dal browser (matita in alto a destra sul file).

## Passo 8 — Prova completa

1. Aprire il gioco e giocare una partita fino alla fine.
2. Nel Foglio, scheda «Risultati», compare una riga anonima.
3. Nel gioco: **Archivio e cruscotto (supervisore)**, scrivere la chiave, **Carica dal server**:
   la partita entra nei conteggi.
4. Cancellare dal Foglio la riga di prova.

## Aggiornare alla versione anonima (dicembre 2026)

Chi ha già lo script della versione con i codici delle squadre fa così, una volta sola:

1. Nel Foglio: **Estensioni → Apps Script**.
2. Selezionare tutto il testo dell'editor (Ctrl+A), cancellarlo e incollare il nuovo `server-google/Code.gs`.
3. Salvare (icona del dischetto).
4. **Esegui il deployment → Gestisci deployment → matita (Modifica) → Versione: Nuova versione →
   Esegui il deployment**. L'indirizzo `/exec` resta lo stesso: `sito/config.js` non cambia.
5. Nel Foglio eliminare le schede «Risultati» e «Codici» (clic destro sul nome della scheda → Elimina).
   Lo script ricrea «Risultati» con le colonne nuove al primo risultato.
6. Prova: nell'editor scegliere `provaScrittura` → **Esegui**; nel Foglio compare una riga; cancellarla.

## Se si modifica lo script

Dopo ogni modifica di `Code.gs`: **Esegui il deployment → Gestisci deployment → matita →
Versione: Nuova versione → Esegui il deployment**. Così l'URL resta lo stesso.

## Che cosa fa lo script

- Accetta una riga per partita, con un codice casuale interno che serve solo a non contare due volte
  la stessa partita.
- Scarta i campi che potrebbero identificare qualcuno (`nome`, `cognome`, `squadra`, `email`,
  `telefono`) e tiene della data solo il giorno, senza orario.
- Inserisce la riga in una posizione a caso del Foglio, così l'ordine delle righe non dice chi ha
  finito quando.
- Rifiuta le partite giocate senza invio.
- Restituisce le righe solo a chi conosce la chiave del supervisore.

## Limiti

- L'URL dello script è nel gioco, quindi è pubblico: chiunque potrebbe inviare righe false.
  Il campo `ripetuta` segnala le partite rigiocate sullo stesso dispositivo.
- Google mette dei limiti all'uso gratuito degli script. Per un corso con alcune decine di squadre
  non dovrebbero essere un problema, ma non sono stati verificati.
- La versione anonima è stata provata con il server locale che si comporta come lo script;
  la prova su Google è quella del passo 6 qui sopra.
