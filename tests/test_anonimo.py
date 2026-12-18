"""Prova della partecipazione anonima e dell'invio al server di prova.

Richiede: l'app servita su ERS_BASE (predefinito http://127.0.0.1:8765/)
e server-esempio/server.py avviato con ERS_KEY=prova-123 sulla porta 8770, con un file dati vuoto.
"""
import asyncio, json, os, urllib.request
from playwright.async_api import async_playwright

BASE = os.environ.get('ERS_BASE', 'http://127.0.0.1:8765/')
EP = os.environ.get('ERS_EP', 'http://127.0.0.1:8770/')
KEY = 'prova-123'
CFG = "window.ERS_CONFIG={endpoint:'%s'};" % EP
ok = True


def esito(cond, testo):
    global ok
    ok &= bool(cond)
    print(('OK   ' if cond else 'NO   ') + testo)


def server_rows():
    return json.load(urllib.request.urlopen(EP + '?chiave=' + KEY))


async def nuova(b, blocca=False):
    ctx = await b.new_context(viewport={'width': 400, 'height': 850}, service_workers='block')
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
    await pg.route('**/config.js', lambda r: r.fulfill(body=CFG, content_type='application/javascript'))
    if blocca:
        await pg.route(EP + '**', lambda r: r.abort())
    await pg.goto(BASE + '?prova=1')
    await pg.wait_for_timeout(700)
    return ctx, pg, errs


async def gioca_e_chiudi(pg, sigla=None, libera=False, pausa=False):
    await pg.click('#freeBtn' if libera else 'text=Iniziamo a giocare')
    await pg.wait_for_timeout(600)
    alias = await pg.evaluate('ERS_TEST.S().alias')
    if pausa:
        await pg.click('#pauseBtn'); await pg.wait_for_timeout(2600); await pg.click('#pauseBtn')
    await pg.evaluate("(function(){var S=ERS_TEST.S();S.q['q1_prova']=0;S.q['q1_altra']=1;ERS_TEST.finish(false)})()")
    await pg.wait_for_timeout(1500)
    return alias


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        ctx, pg, errs = await nuova(b)
        campi = await pg.evaluate("['nome','team','privacy','corso'].map(function(i){return !!document.getElementById(i)})")
        esito(campi == [False, False, False, False], 'scheda iniziale: niente nome, codice, casella o sigla del corso')
        nota = await pg.inner_text('.note.hint')
        esito('anonima' in nota.lower(), 'nota sulla partecipazione anonima: ' + nota[:70])
        await pg.click('text=Iniziamo a giocare'); await pg.wait_for_timeout(600)
        t1 = await pg.inner_text('section.card')
        alias = await pg.evaluate('ERS_TEST.S().alias')
        esito('Il vostro nome per questa partita' in t1 and alias in t1, 'nome estratto a caso mostrato nel turno 1: ' + alias)
        await pg.click('#pauseBtn'); await pg.wait_for_timeout(2600); await pg.click('#pauseBtn')
        await pg.evaluate("(function(){var S=ERS_TEST.S();S.q['q1_prova']=0;S.q['q1_altra']=1;ERS_TEST.finish(false)})()")
        await pg.wait_for_timeout(1500)
        msg = await pg.inner_text('section.card')
        esito('Risultati anonimi inviati' in msg, 'fine partita: messaggio di invio anonimo')
        esito(await pg.evaluate("localStorage.getItem('ers_results')") in (None, '[]'), 'nessuna copia dei risultati sul dispositivo')
        esito(await pg.evaluate("JSON.parse(localStorage.getItem('ers_fatte'))['-']") == 1, 'il dispositivo ricorda solo quante partite ha inviato')
        esito(await pg.locator('text=Copia la riga per il docente').count() == 0, 'nessun pulsante per copiare la riga')
        R = server_rows()
        r = R[0] if R else {}
        esito(len(R) == 1, 'una riga sul server')
        esito(not any(k in r for k in ('nome', 'squadra', 'informativa', 'ricevuto', 'controllo')), 'nessun campo identificativo: ' + ', '.join(sorted(k for k in r if not k.startswith('s')))[:200])
        esito(r.get('corso', '') == '' and len(str(r.get('data_ora'))) == 10, 'nessun corso e sola data: %s' % r.get('data_ora'))
        esito(r.get('pause_n') == 1 and r.get('pause_s', 0) >= 2, 'pause registrate: %s, %s s' % (r.get('pause_n'), r.get('pause_s')))
        esito(r.get('ripetuta') == 'no' and r.get('q1_prova') == 0 and r.get('q1_altra') == 1, 'prima partita non ripetuta; risposte per domanda presenti')

        # seconda partita sullo stesso dispositivo e stessa sigla
        await pg.goto(BASE + '?prova=1'); await pg.wait_for_timeout(600)
        await gioca_e_chiudi(pg)
        R = server_rows()
        esito(len(R) == 2 and sorted(x.get('ripetuta') for x in R) == ['no', 'si'], 'seconda partita segnata come ripetuta')

        # partita senza invio
        await pg.goto(BASE + '?prova=1'); await pg.wait_for_timeout(600)
        await gioca_e_chiudi(pg, libera=True)
        msg = await pg.inner_text('.note.hint >> nth=-1')
        esito(len(server_rows()) == 2 and 'senza invio' in msg.lower(), 'partita senza invio: nulla al server, nulla salvato')
        esito(await pg.evaluate("localStorage.getItem('ers_results')") in (None, '[]'), 'nessuna copia neanche della partita senza invio')

        # campi vietati mandati a mano: il server li scarta
        req = urllib.request.Request(EP, data=json.dumps({'id': 'gmano0001', 'nome': 'Mario Rossi', 'squadra': 'X', 'data_ora': '2026-12-18T10:11:12Z'}).encode(), headers={'Content-Type': 'text/plain'})
        urllib.request.urlopen(req).read()
        r = [x for x in server_rows() if x['id'] == 'gmano0001'][0]
        esito('nome' not in r and 'squadra' not in r and r['data_ora'] == '2026-12-18', 'il server scarta nome e codice e tiene solo la data')

        # cruscotto: solo dati aggregati
        await pg.goto(BASE + '?prova=1'); await pg.wait_for_timeout(600)
        await pg.click('text=Archivio e cruscotto (supervisore)'); await pg.fill('#supKey', KEY); await pg.click('text=Carica dal server')
        await pg.wait_for_timeout(1500)
        testo = await pg.inner_text('section.card')
        esito('Partite ricevute: 3' in testo, 'cruscotto: partite ricevute')
        esito(await pg.locator('#qTab').count() == 1 and 'Domanda per domanda' in testo, 'tabella domanda per domanda')
        esito('Meno di 3 partite' in testo or 'non indicata' in testo, 'professione nascosta sotto le 3 partite')
        esito('Genera i codici' not in testo and 'Elimina' not in testo, 'niente generatore di codici né elenco delle partite')
        await ctx.close()

        # senza rete: la riga resta finché non parte, poi viene cancellata
        ctx, pg, errs2 = await nuova(b, blocca=True)
        await gioca_e_chiudi(pg)
        msg = await pg.inner_text('section.card')
        n_loc = await pg.evaluate("JSON.parse(localStorage.getItem('ers_results')||'[]').length")
        esito('Invio non riuscito' in msg and n_loc == 1, 'senza rete: risultato tenuto sul dispositivo')
        await pg.unroute(EP + '**')
        await pg.goto(BASE + '?prova=1'); await pg.wait_for_timeout(2500)
        n_loc = await pg.evaluate("JSON.parse(localStorage.getItem('ers_results')||'[]').length")
        esito(n_loc == 0 and len(server_rows()) == 4, 'tornata la rete: inviato e cancellato dal dispositivo')
        esito(not errs and not errs2, 'nessun errore JavaScript ' + str(errs + errs2))
        await ctx.close()
        await b.close()
    print('ESITO:', 'tutto corretto' if ok else 'QUALCOSA NON VA')


asyncio.run(main())
