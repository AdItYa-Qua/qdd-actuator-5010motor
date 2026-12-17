import asyncio, sys, threading, functools, http.server, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
FIG = HERE.parent/'docs'/'figures'
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(HERE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.async_api import async_playwright
jobs=[('iso','w=1600&h=1150'),('explode','w=2400&h=900'),('section','w=2000&h=1300&l=-8&r=56&t=41.6&b=-41.6'),('gears','w=1400&h=1400&t=27')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for v,qs in jobs:
            if len(sys.argv)>1 and v not in sys.argv[1:]: continue
            w=int(qs.split('w=')[1].split('&')[0]); h=int(qs.split('h=')[1].split('&')[0])
            pg=await b.new_page(viewport={'width':w,'height':h}); 
            pg.on('console',lambda m: print('console',m.text))
            await pg.goto(f'http://localhost:8765/render.html?view={v}&{qs}'); await pg.wait_for_function('window.DONE===true',timeout=120000)
            await pg.locator('canvas').screenshot(path=str(HERE/f'r_{v}.png')); print('ok',v)
        await b.close()
    for v in ('iso','explode'): shutil.copy(HERE/f'r_{v}.png', FIG/f'r_{v}.png')
asyncio.run(main())
