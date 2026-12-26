import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image
import http.server, threading, functools, socketserver
root='/home/claude/trainashu-slides'
H=functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
class Q(socketserver.TCPServer): allow_reuse_address=True
srv=Q(('127.0.0.1',8765),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1600,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8765/decks/svm/?print=1'); await pg.wait_for_timeout(800)
        els=await pg.query_selector_all('.slide'); imgs=[]
        for i,e in enumerate(els):
            f=f'/home/claude/shots/s{i+1:02d}.png'; await e.screenshot(path=f); imgs.append(f)
        pdf=[Image.open(f).convert('RGB') for f in imgs]
        pdf[0].save(root+'/decks/svm/SVM-train.ashu.pdf',save_all=True,append_images=pdf[1:],resolution=150)
        # home page check
        pg2=await b.new_page(viewport={'width':1280,'height':900}); pg2.on('pageerror',lambda e:errs.append(str(e)))
        await pg2.goto('http://127.0.0.1:8765/'); await pg2.wait_for_timeout(800); await pg2.screenshot(path='/home/claude/shots/home.png',full_page=True)
        pg3=await b.new_page(viewport={'width':390,'height':844}); pg3.on('pageerror',lambda e:errs.append(str(e)))
        await pg3.goto('http://127.0.0.1:8765/decks/svm/#15'); await pg3.wait_for_timeout(2500); await pg3.screenshot(path='/home/claude/shots/mobile15.png')
        print('errors',errs,len(imgs)); await b.close()
asyncio.run(main())
