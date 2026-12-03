import asyncio, sys
from playwright.async_api import async_playwright
PAGES=['index.html','sports.html','events.html','portraits.html','thanks.html','404.html','privacy.html']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((390,844),(1440,900)):
            ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=1)
            pg=await ctx.new_page()
            await pg.route('**/*', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort())
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text else None)
            for name in PAGES:
                await pg.goto(f'http://localhost:8765/{name}', wait_until='load')
                await pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                await pg.wait_for_load_state('load'); await pg.wait_for_timeout(1500)
                await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
                await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,60));}window.scrollTo(0,0);}")
                await pg.wait_for_timeout(800)
                lazyBroken=await pg.evaluate("[...document.images].filter(i=>i.src && !i.closest('[hidden]') && (!i.complete||!i.naturalWidth)).map(i=>i.src)")
                if lazyBroken: print('  BROKEN after scroll:', lazyBroken)
                r=await pg.evaluate("""()=>{
                  const W=document.documentElement.clientWidth, out=[];
                  if(document.documentElement.scrollWidth>W) out.push('page scrollWidth '+document.documentElement.scrollWidth+' > '+W);
                  document.querySelectorAll('h1,h2,h3,p,a,button,label,li,b,span,summary').forEach(el=>{
                    const r=el.getBoundingClientRect(); if(!r.width||el.closest('.mobile-menu,.lb,[hidden]')) return;
                    if(r.right>W+1||r.left<-1) out.push('overflow '+el.tagName+'.'+el.className+' "'+el.textContent.trim().slice(0,40)+'" '+Math.round(r.left)+'-'+Math.round(r.right));
                    if(el.scrollWidth>el.clientWidth+2 && getComputedStyle(el).overflow!=='visible' && el.tagName!=='A') out.push('clipped '+el.tagName+' '+el.textContent.trim().slice(0,30));
                  });
                  const h1=document.querySelector('h1').getBoundingClientRect();
                  const imgs=[...document.images].filter(i=>i.loading!=='lazy' && (!i.complete||!i.naturalWidth)).map(i=>i.src);
                  return {out:out.slice(0,12), h1top:Math.round(h1.top), eagerBroken:imgs};
                }""")
                print(w, name, 'h1top', r['h1top'], 'issues:', r['out'] or 'none', 'broken-eager:', r['eagerBroken'] or 'none')
                await pg.screenshot(path=f'/home/claude/dv/shots/{w}-{name}.png', full_page=True)
            print(w,'js errors:', errs or 'none')
            await ctx.close()
        await b.close()
asyncio.run(main())
