# Dati registrati

La partecipazione è anonima. L'app non chiede nomi né codici; il nome della squadra
è estratto a caso, resta sullo schermo e non viene mai inviato.

## La riga di una partita

Una riga per partita, inviata al Foglio Google a fine partita.

| Campo | Contenuto |
| --- | --- |
| `id` | Codice casuale creato dal dispositivo, solo per non contare due volte la stessa partita. Il dispositivo lo cancella dopo l'invio |
| `data_ora` | Solo la data (AAAA-MM-GG), senza orario |
| `corso` | Sempre vuoto: la sigla del corso non c'è più (colonna tenuta per compatibilità) |
| `variante` | Variante del caso clinico (parametri e pesi cambiano a ogni partita) |
| `modalita` | `squadra` oppure `singolo` |
| `professione` | `infermieri`, `medici`, `gruppo misto`, `altro` o `non indicata` |
| `componenti` | Numero di componenti (1 per chi gioca da solo) |
| `ripetuta` | `si` se lo stesso dispositivo aveva già inviato una partita |
| `esito`, `punti`, `punti_max`, `medaglia` | Come è finita la partita |
| `tempo_s` | Secondi di gioco attivo: l'orologio è fermo durante le spiegazioni, nella demo, nei turni bonus e in pausa |
| `pause_n`, `pause_s` | Quante volte è stata premuta la pausa e quanti secondi è durata in tutto |
| `stabilita_finale` | Stabilità del paziente a fine partita (0–100) |
| `errori_totali`, `errori_critici`, `indizi_totali`, `stanze_al_primo_tentativo` | Totali della partita |
| `sN_esito`, `sN_errori`, `sN_critici`, `sN_indizio`, `sN_punti`, `sN_tempo_s` | Per ogni turno N da 1 a 10 |
| `qN_xxx` | Per ogni domanda scritta del turno N: 1 = giusta al primo tentativo, 0 = sbagliata |
| `demo_vista` | Se la squadra ha completato la demo |

Le prove a scelta libera (ordine SBAR, priorità dei letti, codice della porta) non hanno `qN_xxx`:
per quelle valgono gli errori del turno.

## Come si calcola il tempo

La partita dura al massimo 30 minuti. Il tempo di ogni turno va dall'ingresso nel turno
alla porta aperta o alla soluzione mostrata. L'orologio si ferma durante la spiegazione di fine turno,
nella demo, nei turni bonus e quando la squadra preme «Pausa». Ogni 20 secondi di gioco
la stabilità del paziente perde un punto.

## Che cosa resta e dove

- **Nel Foglio Google**: le righe anonime, in posizione casuale. Il docente può scaricarle
  e svuotare il Foglio quando vuole.
- **Sul dispositivo**: nulla, dopo l'invio riuscito. Resta solo il numero di partite inviate,
  senza risultati, che serve a segnare le partite ripetute.
- **Nel cruscotto**: solo dati aggregati (partite, esiti, dove si sbaglia di più, domanda per domanda,
  professione solo da 3 partite in su).
- **Riepilogo a fine partita**: solo sullo schermo della squadra, mai inviato.

## Limiti da conoscere

- In un corso piccolo una combinazione rara (per esempio l'unica squadra di medici in un giorno) può restare
  riconoscibile anche senza nome: nelle analisi riportare i gruppi solo da 3 partite in su.
- Chiunque abbia l'indirizzo dello script può inviare righe: nelle analisi si possono escludere
  le partite `ripetuta = si`.
- Che questi dati siano anonimi lo conferma il DPO.
