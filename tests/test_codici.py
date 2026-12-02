"""Prova codici squadra, prova libera, generatore di codici e invio al server di prova.

Richiede: l'app servita su ERS_BASE (predefinito http://127.0.0.1:8765/)
e server-esempio/server.py avviato con ERS_KEY=prova-123 sulla porta 8770.
"""
import asyncio, json, os, random
from playwright.async_api import async_playwright

BASE = os.environ.get('ERS_BASE', 'http://127.0.0.1:8765/')
EP = os.environ.get('ERS_EP', 'http://127.0.0.1:8770/')
KEY = 'prova-123'
CFG = "window.ERS_CONFIG={endpoint:'%s'};" % EP
ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def codice(p):
    b = p + '-' + ''.join(random.choice(ABC) for _ in range(4))
    return b + ABC[sum((i + 1) * ord(c) for i, c in enumerate(b)) % 32]


def riga(cod, corso, i):
    r = {'id': 'gt%s%02d' % (cod.replace('-', '')[-5:].lower(), i), 'data_ora': '2026-12-02T10:%02d:00.000Z' % i,
         'corso': corso, 'variante': 'B1', 'squadra': cod, 'professione': 'infermieri', 'componenti': 3,
         'esito': 'uscito', 'punti': 500, 'punti_max': 700, 'medaglia': 'Argento', 'tempo_s': 1500,
         'stabilita_finale': 70, 'errori_totali': 3, 'errori_critici': 1, 'indizi_totali': 0,
         'stanze_al_primo_tentativo': 5, 'demo_vista': 'si'}
    for k in range(1, 11):
        r['s%d_esito' % k] = 'aperta'; r['s%d_errori' % k] = 1 if k == 4 else 0
        r['s%d_critici' % k] = 0; r['s%d_indizio' % k] = 0; r['s%d_punti' % k] = 100; r['s%d_tempo_s' % k] = 120
    return r


async def pagina(b):
    ctx = await b.new_context(viewport={'width': 400, 'height': 850}, accept_downloads=True, service_workers='block')
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
    await pg.route('**/config.js', lambda r: r.fulfill(body=CFG, content_type='application/javascript'))
    await pg.goto(BASE)
    await pg.wait_for_timeout(700)
    return ctx, pg, errs


async def main():
    ok = True
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1) schermata iniziale: codice mancante, errato, valido, prova libera
        ctx, pg, errs = await pagina(b)
        await pg.click('text=Iniziamo a giocare')
        m1 = await pg.inner_text('#codeMsg')
        await pg.fill('#team', 'SEPSI1226-AAAAA')
        await pg.click('text=Iniziamo a giocare')
        m2 = await pg.inner_text('#codeMsg')
        c = codice('sepsi1226'.upper())
        await pg.fill('#team', c.lower())
        await pg.click('text=Iniziamo a giocare')
        await pg.wait_for_timeout(900)
        in_gioco = await pg.locator('#hud').is_visible()
        print('1. senza codice:', m1[:60], '| errato:', m2[:40], '| valido (scritto in minuscolo) entra in gioco:', in_gioco)
        ok &= in_gioco and 'codice' in m1.lower() and 'non valido' in m2
        await pg.goto(BASE)
        await pg.wait_for_timeout(600)
        await pg.click('#freeBtn')
        await pg.wait_for_timeout(900)
        print('   prova libera entra in gioco:', await pg.locator('#hud').is_visible(), '| errori pagina:', errs)
        ok &= not errs
        await ctx.close()

        # 2) supervisore: genera e registra i codici
        ctx, pg, errs = await pagina(b)
        await pg.locator('button', has_text='Archivio').first.click()
        await pg.wait_for_timeout(600)
        await pg.fill('#supKey', KEY)
        await pg.click('text=Genera i codici delle squadre')
        await pg.fill('#genSigla', 'ecm 12/26')
        await pg.fill('#genN', '5')
        await pg.click('#genBtn')
        codici = [await x.inner_text() for x in await pg.locator('#genTab td.code').all()]
        async with pg.expect_download() as di:
            await pg.click("text=Scarica l'elenco (CSV)")
        d = await di.value
        txt = open(await d.path(), encoding='utf-8-sig').read()
        await pg.click('#genReg')
        await pg.wait_for_timeout(1500)
        reg = await pg.locator('#genReg').locator('xpath=../following-sibling::p[1]').inner_text()
        print('2. codici generati:', codici, '| CSV righe:', txt.count('\n'), '|', reg)
        ok &= len(set(codici)) == 5 and all(x.startswith('ECM1226-') for x in codici) and 'registrati' in reg and '5' in reg
        await ctx.close()

        # 3) due dispositivi inviano risultati; uno usa un codice gia' usato, uno un codice non registrato
        estraneo = codice('ECM1226')
        while estraneo in codici:
            estraneo = codice('ECM1226')
        dev = [[riga(codici[0], 'ECM1226', 1), riga(codici[1], 'ECM1226', 2)],
               [riga(codici[1], 'ECM1226', 3), riga(estraneo, 'ECM1226', 4), dict(riga('', 'prova libera', 5), squadra='')]]
        for lote in dev:
            ctx, pg, errs = await pagina(b)
            await pg.evaluate("r=>localStorage.setItem('ers_results',JSON.stringify(r))", lote)
            await pg.reload()
            await pg.wait_for_timeout(2500)
            await ctx.close()

        # 4) cruscotto con la chiave: righe, controlli, filtro per corso
        ctx, pg, errs = await pagina(b)
        await pg.evaluate("r=>localStorage.setItem('ers_results',JSON.stringify(r))", [riga(codice('ALTRO'), 'ALTRO', 9)])
        await pg.locator('button', has_text='Archivio').first.click()
        await pg.wait_for_timeout(600)
        await pg.fill('#supKey', KEY)
        await pg.click('text=Carica dal server')
        await pg.wait_for_timeout(2500)
        st = await pg.inner_text('section.card p.muted >> nth=0')
        ctl = [await x.inner_text() for x in await pg.locator('td.ctl').all()]
        corsi = await pg.locator('#fCorso option').count()
        await pg.select_option('#fCorso', 'ECM1226')
        await pg.wait_for_timeout(300)
        n_ecm = (await pg.inner_text('.kpis div >> nth=0')).split('\n')[0]
        print('3. cruscotto:', st, '| controlli:', ctl, '| corsi nel filtro:', corsi - 1, '| partite ECM1226:', n_ecm)
        ok &= ('codice già usato' in ctl and 'codice non registrato' in ctl and corsi == 3 and n_ecm == '4')
        await pg.fill('#supKey', 'sbagliata')
        await pg.click('text=Carica dal server')
        await pg.wait_for_timeout(2000)
        st2 = await pg.inner_text('section.card p.muted >> nth=0')
        print('   chiave sbagliata:', st2[:80], '| errori pagina:', errs)
        ok &= st2.startswith('Chiave non valida') and not errs
        await ctx.close()
        await b.close()
    print('ESITO:', 'tutto corretto' if ok else 'QUALCOSA NON VA')


asyncio.run(main())
