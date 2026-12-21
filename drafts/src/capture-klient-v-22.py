import asyncio,json,os,math,sys
from playwright.async_api import async_playwright
def seg(a,b,n): return [a+(b-a)*(0.5-0.5*math.cos(math.pi*i/n)) for i in range(1,n+1)]
async def run(name,url,plan):
  os.makedirs(name,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server'])
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2.5,is_mobile=True,has_touch=True)
    await pg.goto(url,wait_until='networkidle')
    H=await pg.evaluate('document.documentElement.scrollHeight')
    for y in range(0,H,300):
      await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(100)
    await pg.wait_for_timeout(1200)
    await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(800)
    await pg.add_style_tag(content='::-webkit-scrollbar{display:none}html{scrollbar-width:none;scroll-behavior:auto!important}')
    k=0; cur=0; cuts=[]; marks={}
    async def shot():
      nonlocal k
      await pg.screenshot(path=f'{name}/{k:04d}.jpg',type='jpeg',quality=90); k+=1
    async def ytop(sel,off):
      return await pg.evaluate(f'(()=>{{const e={sel};return e.getBoundingClientRect().top+scrollY+({off})}})()')
    for st in plan:
      if st[0]=='hold':
        for _ in range(st[1]): await shot()
      elif st[0]=='scroll':
        t=await ytop(st[1],st[2]); n=st[3]
        for y in seg(cur,t,n):
          await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(25); await shot()
        cur=t
      elif st[0]=='jump':
        t=await ytop(st[1],st[2]); await pg.evaluate(f'window.scrollTo(0,{t})'); await pg.wait_for_timeout(300); cur=t; cuts.append(k)
      elif st[0]=='mark': marks[st[1]]=k
      elif st[0]=='js':
        await pg.evaluate(st[1]); await pg.wait_for_timeout(60)
      elif st[0]=='type':
        sel,txt,per=st[1],st[2],st[3]
        for i in range(1,len(txt)+1):
          await pg.evaluate(f'(()=>{{const e=document.querySelector({json.dumps(sel)});const pr=e.tagName=="TEXTAREA"?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(pr,"value").set.call(e,{json.dumps(txt[:i])});e.dispatchEvent(new Event("input",{{bubbles:true}}));e.dispatchEvent(new Event("change",{{bubbles:true}}))}})()')
          await pg.wait_for_timeout(40)
          for _ in range(per): await shot()
    json.dump({'n':k,'cuts':cuts,'marks':marks},open(f'{name}/meta.json','w'))
    print(name,k,cuts,marks)
    await b.close()


Q=lambda q: f'document.querySelector({json.dumps(q)})'
H3=lambda t: f'[...document.querySelectorAll("h3")].find(e=>e.innerText.includes({json.dumps(t)}))'
H2=lambda t: f'[...document.querySelectorAll("h2")].find(e=>e.innerText.includes({json.dumps(t)}))'
plan=[('hold',10),('scroll',H3('ВиК'),-330,40),('mark','vik'),('hold',58),
 ('jump',H2('Завършени'),-150),('mark','proekti'),('hold',8),('scroll',H2('Завършени'),640,36),('hold',8),
 ('jump','document.querySelector("form")',-66),('mark','form'),('hold',6),
 ('type','input[name=name]','Иван',3),('hold',3),('type','input[name=phone]','0888 000 000',2),('hold',3),
 ('type','textarea[name=message]','Спука се тръба в банята. Може ли утре сутрин?',1),('hold',4),
 ('js','document.querySelector("#privacyAccepted").click()'),('mark','check'),('hold',6),
 ('scroll','document.querySelector("button[type=submit]")',-600,18),('mark','submit'),('hold',50)]
asyncio.run(run('renova','http://localhost:3123/',plan))
