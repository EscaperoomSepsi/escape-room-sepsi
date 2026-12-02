# Dati registrati e percorso verso il supervisore

## Che cosa viene registrato

Una riga per partita, cioè per squadra. Nessun nome e cognome viene chiesto.

| Campo | Significato |
| --- | --- |
| `id` | Identificativo casuale della partita |
| `data_ora` | Data e ora di fine partita |
| `corso` | Sigla del corso, presa dal codice della squadra; `prova libera` senza codice |
| `variante` | Variante del caso giocata |
| `squadra` | Codice della squadra, per esempio `SEPSI1226-K7Q4M`; vuoto nella prova libera |
| `professione` | Infermieri, medici o gruppo misto |
| `componenti` | Numero di persone |
| `esito` | `uscito`, `tempo scaduto` oppure `paziente instabile` |
| `punti`, `punti_max`, `medaglia` | Punteggio |
| `tempo_s` | Durata in secondi |
| `stabilita_finale` | Stabilità del paziente a fine partita |
| `errori_totali`, `errori_critici`, `indizi_totali` | Totali della partita |
| `stanze_al_primo_tentativo` | Turni a punteggio risolti senza errori |
| `s1_…` fino a `s10_…` | Per ogni turno: `esito`, `errori`, `critici`, `indizio`, `punti`, `tempo_s` |
| `demo_vista` | Se la squadra ha completato la demo prima di giocare |
| `ricevuto`, `controllo` | Aggiunti dal Foglio Google: ora di arrivo ed esito del controllo sul codice |

I nomi delle colonne che iniziano con `s` e il campo `stanze_al_primo_tentativo` conservano
la parola «stanza» delle prime versioni: non vanno cambiati, altrimenti i file già raccolti
non si leggono più.

## Che cosa vede il supervisore

In «Archivio e cruscotto (supervisore)»:

- quante partite, quante arrivate alla fine, quante fermate dal tempo o dal paziente instabile;
- punteggio e tempo mediani;
- «Dove si sbaglia di più»: per ogni turno errori medi, risolti al primo tentativo,
  errori critici, soluzioni mostrate e tempo medio, in ordine dal turno con più errori;
- riepilogo per professione;
- elenco delle partite con squadra o utente, esito, punti, tempo, errori e ultimo turno raggiunto;
- download di un unico file CSV.

## Come arrivano i risultati

1. A fine partita la riga viene salvata sul dispositivo (le ultime 300).
2. Se in `sito/config.js` c'è l'indirizzo dello script Google, la riga viene inviata.
   Se l'invio non riesce, viene ritentato alla successiva apertura dell'app e quando torna la rete.
   Le partite in prova libera non vengono mai inviate.
3. Lo script la scrive nel Foglio, scheda «Risultati», e compila la colonna `controllo`
   (codice già usato, non registrato, non valido).
4. Il cruscotto legge le righe con la chiave del supervisore, che resta solo sul suo dispositivo.
5. Senza indirizzo, la squadra passa la riga al supervisore («Copia la riga per il docente»
   o CSV) e lui la incolla in «Aggiungi le righe ricevute dai gruppi».

## Limiti da conoscere

- I codici non contengono nomi, ma l'elenco del docente li collega alle squadre: i risultati
  restano dati riferibili a persone. Servono informativa e base giuridica.
- L'indirizzo dello script è pubblico: chiunque può inviare righe. I codici registrati e la colonna
  `controllo` servono a riconoscere quelle estranee.
- Dal cruscotto «Elimina» cancella solo le righe salvate sul dispositivo; quelle del Foglio
  si cancellano dal Foglio.
- I valori di `esito` cambiano lingua con la versione del gioco: nello stesso corso conviene usare
  una sola lingua.
- Le soluzioni sono leggibili nel codice della pagina: il punteggio vale per la didattica,
  non come prova d'esame.
