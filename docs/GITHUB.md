# Mettere il progetto su GitHub e pubblicare il gioco

Non serve installare nulla: basta il browser, da computer.

## 1. Creare il repository

1. Accedere a GitHub con il proprio account.
2. In alto a destra: **+** → **New repository**.
3. Nome: `escape-room-sepsi`.
4. Visibilità: **Public**. Con l'account gratuito, GitHub Pages pubblica solo da repository pubblici.
   Il codice del gioco diventa leggibile da tutti; la chiave del supervisore e i risultati no,
   perché stanno nel Foglio Google e non nel repository.
5. Spuntare **Add a README file**.
6. **Create repository**.

## 2. Caricare i file

1. Decomprimere lo ZIP sul computer.
2. Nel repository: **Add file** → **Upload files**.
3. Aprire la cartella `escape-room-sepsi` e trascinare nel browser il suo contenuto:
   le cartelle `src`, `sito`, `tools`, `tests`, `server-esempio`, `server-google`, `docs`
   e i file `README.md`, `build.sh`.
4. In fondo: messaggio «Prima versione», poi **Commit changes**.

I file nascosti (`.gitignore` e la cartella `.github`) spesso non si vedono nel computer.
Si creano dal browser:

1. **Add file** → **Create new file**.
2. Nome del file: `.github/workflows/pubblica.yml` (le barre creano le cartelle).
3. Incollare il contenuto del file `pubblica.yml` che si trova in `docs/pubblica.yml`.
4. **Commit changes**.

## 3. Attivare la pubblicazione

1. **Settings** → **Pages**.
2. **Source**: **GitHub Actions**.
3. Scheda **Actions** → a sinistra **Pubblica il gioco** → **Run workflow** → **Run workflow**.
4. Dopo circa un minuto il gioco è all'indirizzo
   `https://<nome-utente>.github.io/escape-room-sepsi/` (inglese: aggiungere `en/`).

La pubblicazione parte solo quando si preme **Run workflow**: le modifiche caricate
non vanno online finché non lo si decide.

## 4. Aggiornare il gioco

1. Caricare i file nuovi con **Upload files** (sostituiscono quelli vecchi).
2. **Actions** → **Pubblica il gioco** → **Run workflow**.
3. Chi ha installato l'app riceve la nuova versione alla successiva apertura con la rete.

## 5. Lavorare con Claude sul repository

Quando l'account GitHub verrà collegato a Claude, Claude potrà fare le modifiche
direttamente nel repository. Fino ad allora: Claude prepara i file, lei li carica.
