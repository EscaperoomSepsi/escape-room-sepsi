import asyncio, json, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build")+os.sep
os.makedirs(OUT,exist_ok=True)
from playwright.async_api import async_playwright
BASE=os.environ.get("ERS_BASE","http://127.0.0.1:8765/")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for path in ["","en/"]:
            ctx=await b.new_context(viewport={"width":400,"height":850});pg=await ctx.new_page()
            errs=[];ext=[];bad=[]
            pg.on("pageerror",lambda e:errs.append(str(e)[:100]))
            pg.on("request",lambda r:ext.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") and not r.url.startswith("blob:") else None)
            pg.on("response",lambda r:bad.append((r.status,r.url)) if r.status>=400 else None)
            await pg.goto(BASE+path);await pg.wait_for_timeout(800)
            ready=await pg.evaluate("navigator.serviceWorker.ready.then(r=>!!r.active)")
            await pg.wait_for_timeout(1500)
            keys=await pg.evaluate("caches.keys()")
            n=await pg.evaluate("caches.open('%s').then(c=>c.keys()).then(k=>k.length)"%keys[0]) if keys else 0
            man=await pg.evaluate("fetch(document.querySelector('link[rel=manifest]').href).then(r=>r.json())")
            icons=await pg.evaluate("Promise.all(%s.map(u=>fetch(new URL(u,document.querySelector('link[rel=manifest]').href)).then(r=>r.status)))"%json.dumps([i['src'] for i in man['icons']]))
            fonts=await pg.evaluate("Promise.all(['400 16px \"IBM Plex Sans\"','600 16px \"IBM Plex Sans\"','500 16px \"IBM Plex Mono\"','600 16px \"IBM Plex Mono\"'].map(f=>document.fonts.load(f).then(l=>l.length>0&&l[0].status==='loaded')))")
            fam=await pg.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily.slice(0,30)")
            print(path or "it/","| sw attivo:",ready,"| cache:",keys,n,"file | manifest:",man['name'],man['display'],"icone",icons,"| caratteri",fonts,fam,"| richieste esterne:",ext,"| errori:",errs,bad)
            # senza rete
            await ctx.set_offline(True);await pg.reload();await pg.wait_for_timeout(1500)
            print("   senza rete:",await pg.title(),"| THREE:",await pg.evaluate("typeof THREE"),"| pulsante avvio:",await pg.locator("button.primary").first.inner_text(),"| errori:",errs)
            await pg.screenshot(path=OUT+"app_%s.png"%(path.strip('/') or 'it'))
            await ctx.close()
        await b.close()
asyncio.run(main())
