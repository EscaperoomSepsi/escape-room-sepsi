import asyncio,re
from playwright.async_api import async_playwright
MOCK="""
window.__store={};window.__dl=[];
window.claude={use:function(n){
  if(n==='db')return Promise.resolve({collection:function(c){return {
    doc:function(id){return {set:function(d){window.__store[id]=JSON.parse(JSON.stringify(d));return Promise.resolve()},delete:function(){delete window.__store[id];return Promise.resolve()}}},
    limit:function(){return this},
    get:function(){return Promise.resolve({docs:Object.keys(window.__store).map(function(k){return {id:k,data:function(){return window.__store[k]}}})})}}}});
  if(n==='downloads')return Promise.resolve({save:function(o){window.__dl.push(o);return Promise.resolve({status:'saved'})}});
  return Promise.resolve(null)}};
"""
def news(fr,sp,ps,fc,t):
    a=3 if fr>=25 else 2 if fr>=21 else 0
    b=3 if sp<=91 else 2 if sp<=93 else 1 if sp<=95 else 0
    c=3 if ps<=90 else 2 if ps<=100 else 1 if ps<=110 else 0
    d=3 if fc>=131 else 2 if fc>=111 else 1 if fc>=91 else 0
    e=2 if t>=39.1 else 1 if t>=38.1 else 0
    return [a,b,0,c,d,3,e]
import sys
THREE3D=len(sys.argv)>1
import random
ABC="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
def nuovo_codice(prefisso="PROVA"):
    b=prefisso+"-"+"".join(random.choice(ABC) for _ in range(4))
    return b+ABC[sum((i+1)*ord(ch) for i,ch in enumerate(b))%32]
CODICE=nuovo_codice()
import os
BASE=os.environ.get("ERS_BASE","http://127.0.0.1:8765/")
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build")+os.sep
os.makedirs(OUT,exist_ok=True)
V="text=Prova ad aprire la porta"
CODES=['0294','0705','1968','0263','4410','0568','0404','0705','0908','1806','0263']
async def typ(pg,code):
    for ch in code: await pg.click(f".lock:not(.open) .keypad button[data-d='{ch}']")
    await pg.wait_for_timeout(420)
async def unlock(pg,code,wrong=0):
    for w in range(wrong):
        await typ(pg,'0000');print("   codice errato",w+1,":",(await pg.inner_text(".lock [aria-live]"))[:90])
    if wrong and THREE3D:
        await pg.wait_for_timeout(1500);await pg.locator('.lock').screenshot(path=OUT+'lock.png')
    assert await pg.locator("#nextRoom").is_disabled()
    await typ(pg,code)
    if wrong: await pg.locator('.card').last.screenshot(path=OUT+'lockopen.png')
async def nxt(pg):
    if await pg.locator(".lock:not(.open)").count():
        n=await pg.inner_text(".room-num");await unlock(pg,CODES[int(n)-1],wrong=(3 if int(n)==1 else 0))
    await pg.locator("#nextRoom").click();await pg.wait_for_timeout(150)
    if await pg.locator(".lock:not(.open)").count() and not await pg.locator("#app form, .zones, .dial, .choice").count():
        print("   ultima porta:",(await pg.inner_text(".room-head h2")));await unlock(pg,CODES[10]);await pg.locator("#nextRoom").click();await pg.wait_for_timeout(200)
async def exam_all(pg,n=5):
    for i in range(n):
        await pg.click(f".tabs button >> nth={i}")
        for z in range(4): await pg.click(f".zones button >> nth={z}")
async def full(b):
    errs=[];ctx=await b.new_context(viewport={"width":400,"height":900});pg=await ctx.new_page()
    pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto(BASE)
    await pg.select_option("#prof","medici");await pg.click("text=Iniziamo a giocare")
    await exam_all(pg)
    # errore critico voluto: Franca in routine
    for k,j in [("ada",1),("bruno1",0),("carla",2),("elio",1),("franca",2)]: await pg.click(f"#pr_{k} button[data-k='{j}']")
    await pg.click("#src1 button[data-k='1']")
    await pg.click(V);print("R1 critico:",(await pg.inner_text(".note.ko"))[:110],"| stab",await pg.inner_text("#stabNum"))
    await pg.click("#pr_franca button[data-k='0']");await pg.click(V);print("R1 ferita:",(await pg.inner_text(".note.ko"))[:70]);await pg.click("#src1 button[data-k='0']");await pg.click(V);print("R1:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg)
    for z in range(6): await pg.click(f".zones button >> nth={z}")
    vals=[await pg.inner_text(f"#nv{i}") for i in range(7)];print("R2 valori:",vals)
    n=lambda s: float(re.search(r"[\d,]+",s).group().replace(",","."))
    pts=news(n(vals[0]),n(vals[1]),n(vals[3]),n(vals[4]),n(vals[6]))
    for i,v in enumerate(pts): await pg.click(f"#nr{i} .pts button >> nth={v}")
    await pg.click(V);print("R2:",await pg.inner_text(".note.ok b >> nth=0"),"| totale",sum(pts));await nxt(pg)
    for k in "SBAR": await pg.click(f"button.opt[data-k='{k}']")
    await pg.click(V);print("R3:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg)
    for k,nn in [(0,1),(1,2),(2,2)]:
        for _ in range(nn): await pg.click(f"#dial{k} button >> nth=1")
    await pg.click(V);print("R4:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg)
    kg=int(re.search(r"\((\d+) kg\)",await pg.inner_text(".card p >> nth=0")).group(1))
    for i in range(10): await pg.click(f"#acts button[data-k='{i}']")
    await pg.click("#acts button[data-k='10']")   # errore critico: aspettare le emocolture
    await pg.fill("#vol",str(30*kg));await pg.click(V);print("R5 critico:",(await pg.inner_text(".note.ko"))[:90])
    await pg.click("#acts button[data-k='10']");await pg.click(V);print("R5:",await pg.inner_text(".note.ok b >> nth=0"),"| kg",kg);await nxt(pg)
    await pg.click(".zones button >> nth=2");t=await pg.inner_text(".notebook");m=re.search(r"PA (\d+)/(\d+)",t);pam=round((int(m.group(1))+2*int(m.group(2)))/3)
    await pg.fill("#pam",str(pam));await pg.click("#vaso button[data-k='0']");await pg.click("#acc button[data-k='0']")
    for _ in range(2): await pg.click("#tgt button >> nth=1")
    await pg.click(V);print("R6:",await pg.inner_text(".note.ok b >> nth=0"),"| PAM",pam);await nxt(pg)
    print("R7 testata:",(await pg.inner_text(".room-head .kicker")));stab0=await pg.inner_text("#stabNum")
    await pg.click("#ped1 button[data-k='0']");await pg.click("#ped2 button[data-k='1']");await pg.click("#ped4 button[data-k='0']")
    await pg.click(V);print("R7 errore fuori punteggio, stab prima/dopo:",stab0,await pg.inner_text("#stabNum"))
    await pg.click("#ped2 button[data-k='0']")
    for _ in range(2): await pg.click("#bolo button >> nth=1")
    await pg.click(V);print("R7:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg)
    for i in range(5): await pg.click(f"#lab1 button[data-k='{i}']")
    for c in ["lab2","lab3","lab4"]: await pg.click(f"#{c} button[data-k='0']")
    await pg.click(V);print("R8:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg);await pg.wait_for_timeout(500)
    print("R9 testata:",(await pg.inner_text(".room-head .kicker")),"|",(await pg.inner_text(".room-head h2")));t0=await pg.inner_text("#clock")
    if THREE3D:
        for i in range(6): await pg.click(f".zones button >> nth={i}")
        print("R9 taccuino:",(await pg.inner_text(".notebook")).replace("\n"," / ")[:260])
    await pg.wait_for_timeout(2500)
    for c in ["icu1","icu2","icu5"]: await pg.click(f"#{c} button[data-k='0']")
    for i in range(5): await pg.click(f"#icu3 button[data-k='{i}']")
    for i in range(4): await pg.click(f"#icu6 button[data-k='{i}']")
    await pg.click(f"#icu6 button[data-k='6']")
    await pg.click(V);print("R9 errore critico fuori punteggio:",(await pg.inner_text("[aria-live] .note"))[:90])
    await pg.click(f"#icu6 button[data-k='6']");await pg.click(f"#icu6 button[data-k='4']")
    for _ in range(2): await pg.click("#icu4 button >> nth=0")
    await pg.click(V);print("R9:",await pg.inner_text(".note.ok b >> nth=0"),"| orologio prima/dopo:",t0,await pg.inner_text("#clock"));await nxt(pg);await pg.wait_for_timeout(500)
    print("R10 testata:",(await pg.inner_text(".room-head .kicker")),"|",(await pg.inner_text(".room-head h2")))
    for i in range(4): await pg.click(f"#sv1 button[data-k='{i}']")
    for i in range(3): await pg.click(f"#sv2 button[data-k='{i}']")
    await pg.click("#sv8 button[data-k='0']")
    for i in range(5): await pg.click(f"#sv9 button[data-k='{i}']")
    await pg.click("#sv10 button[data-k='0']")
    for i in range(6): await pg.click(f"#sv3 button[data-k='{i}']")
    await pg.click("#sv3 button[data-k='6']")
    for i in range(4): await pg.click(f"#sv5 button[data-k='{i}']")
    await pg.click("#sv6 button[data-k='0']")
    for i in range(3): await pg.click(f"#sv7 button[data-k='{i}']")
    for _ in range(2): await pg.click("#sv4 button >> nth=1")
    await pg.click(V);print("R10 errore critico fuori punteggio:",(await pg.inner_text("[aria-live] .note"))[:80])
    await pg.click("#sv3 button[data-k='6']")
    await pg.click(V);print("R10:",await pg.inner_text(".note.ok b >> nth=0"));await nxt(pg);await pg.wait_for_timeout(500)
    print("FINE:",(await pg.inner_text(".score")).replace("\n"," "),"|",await pg.inner_text(".medal"))
    print((await pg.inner_text("table.res")).replace("\n"," | ")[:520])
    rec=await pg.evaluate("JSON.parse(localStorage.getItem('ers_results'))[0]");print("CSV:",{k:rec[k] for k in ["variante","punti","punti_max","errori_totali","errori_critici","stanze_al_primo_tentativo","s1_critici","s7_punti","s7_esito","modalita","professione","ripetuta","pause_n","pause_s"]},"| domande:",sorted(k for k in rec if k.startswith("q")),"| vietati:",[k for k in ("nome","squadra","informativa") if k in rec])
    await pg.screenshot(path=OUT+"fine.png",full_page=True)
    print("RIEPILOGO:",(await pg.inner_text("#riepilogo")).replace("\n"," / ")[:700]);await pg.locator("#riepilogo").screenshot(path="/home/claude/app/anteprima-riepilogo.png")
    btns=[await x.inner_text() for x in await pg.locator("button").all()];print("PULSANTI FINALI:",btns)
    async with pg.expect_download(timeout=8000) as di:
        await pg.locator("button",has_text="CSV").first.click()
    d=await di.value;pth=await d.path();raw=open(pth,'rb').read();print("DOWNLOAD:",d.suggested_filename,len(raw),"byte | BOM:",raw[:3]==b'\xef\xbb\xbf',"| righe:",raw.decode('utf8').count('\r\n'))
    print("ERRORI:",errs);await ctx.close()
async def look(b):
    ctx=await b.new_context(viewport={"width":400,"height":1700});pg=await ctx.new_page()
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto(BASE);await pg.click('text=Iniziamo a giocare');await pg.wait_for_timeout(600)
    await pg.click(".tabs button >> nth=4");await pg.click(".zones button >> nth=4");await pg.click("#pr_franca button[data-k='0']");await pg.click("#pr_ada button[data-k='1']");await pg.wait_for_timeout(500)
    await pg.screenshot(path=OUT+"r1.png");print("look errs",errs);await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        await full(b)
        if not THREE3D: await look(b)
        await b.close()
asyncio.run(main())
