import os
from contextlib import contextmanager
URL='https://arena.invalid/'
CSP="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-src 'none'; object-src 'none'; worker-src 'none'"
@contextmanager
def engine():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as w:
        for opts in ([{'channel':'msedge'},{}] if os.name=='nt' else [{}]):
            try:
                b=w.chromium.launch(chromium_sandbox=True,**opts)
                break
            except Exception as ex:err=ex
        else:raise RuntimeError('No sandboxed Edge/Chromium. Check SETUP.md. '+str(err)[:150])
        try:yield b
        finally:b.close()
def check(browser,html,folder,probes=None):
    from playwright.sync_api import expect
    results=[]
    def run(name,case,width=1280):
        ctx=browser.new_context(viewport={'width':width,'height':840},accept_downloads=False,service_workers='block')
        try:
            page=ctx.new_page()
            page.set_default_timeout(2200)
            def route(r):
                if r.request.url==URL and r.request.resource_type=='document':
                    r.fulfill(body=html,content_type='text/html; charset=utf-8',headers={'Content-Security-Policy':CSP})
                else:r.abort()
            ctx.route('**/*',route)
            ctx.route_web_socket('**/*',lambda ws:ws.close())
            page.goto(URL,wait_until='domcontentloaded',timeout=5000)
            el=page.get_by_test_id
            rows=el('incident')
            def add(t='Alert',priority='P2'):
                el('title').fill(t);el('priority').select_option(priority);el('create').click()
            def counts(*values):
                for key,val in zip(['total','open-count','resolved-count'],values):
                    expect(el(key)).to_have_text(str(val),timeout=1100)
            case(page,el,rows,add,counts)
            if name in ['Reopen','Phone layout']:
                page.screenshot(path=str(folder/(name.split()[0]+'.png')),timeout=3000)
            results.append([name,'PASS',''])
        except Exception as ex:results.append([name,'FAIL',(str(ex) or type(ex).__name__)[:330]])
        finally:ctx.close()
    def text(r,k,v):expect(r.get_by_test_id(k)).to_have_text(v,timeout=1000)
    def initial(p,e,r,a,c):
        c(0,0,0);a('   ');expect(r).to_have_count(0,timeout=900);c(0,0,0)
    def create(p,e,r,a,c):
        a('  Card outage  ','P1');c(1,1,0)
        text(r,'name','Card outage');text(r,'severity','P1');text(r,'status','open')
        if r.get_by_test_id('name').text_content()!='Card outage':raise ValueError('Title is not trimmed')
        expect(e('title')).to_have_value('',timeout=900)
    def reopen(p,e,r,a,c):
        a();r.get_by_test_id('toggle').click();c(1,0,1);text(r,'status','resolved')
        r.get_by_test_id('toggle').click();c(1,1,0);text(r,'status','open')
    def filters(p,e,r,a,c):
        a('North');r.get_by_test_id('toggle').click();a('North API');a('South')
        e('search').fill('orTH');e('filter').select_option('open')
        expect(r).to_have_count(1,timeout=1000);text(r,'name','North API');c(3,2,1)
        e('filter').select_option('resolved');text(r,'name','North')
    def persist(p,e,r,a,c):
        a('Keep me','P4');r.get_by_test_id('toggle').click();e('filter').select_option('open');e('search').fill('none')
        p.reload(timeout=5000);c(1,0,1)
        expect(r).to_have_count(1,timeout=1000)
        text(r,'name','Keep me');text(r,'severity','P4');text(r,'status','resolved')
        expect(e('search')).to_have_value('',timeout=900);expect(e('filter')).to_have_value('all',timeout=900)
    def duplicates(p,e,r,a,c):
        a('Same','P1');a('Same','P3');expect(r).to_have_count(2,timeout=900)
        r.first.get_by_test_id('toggle').click();c(2,1,1);text(r.last,'status','open')
    def literal(p,e,r,a,c):
        a('<b>Latency & errors</b>');text(r,'name','<b>Latency & errors</b>')
    def phone(p,e,r,a,c):
        a('API unavailable');c(1,1,0)
        if p.evaluate('document.documentElement.scrollWidth>innerWidth+1'):raise ValueError('Page overflows viewport')
        expect(r.get_by_test_id('toggle')).to_be_visible(timeout=900)
    if probes is not None:
        for item in probes[:2]:
            def probe(p,e,r,a,c):
                asserted=False
                if not isinstance(item,dict) or not isinstance(item.get('steps'),list) or len(item['steps'])>12:raise ValueError('Invalid test')
                for step in item['steps']:
                    op,*args=step
                    if op=='add':a(*args)
                    elif op=='toggle':r.nth(args[0]).get_by_test_id('toggle').click()
                    elif op=='filter':e('filter').select_option(args[0])
                    elif op=='search':e('search').fill(args[0])
                    elif op=='reload':p.reload(timeout=5000)
                    elif op=='counts' and len(args)==3:c(*args);asserted=True
                    elif op=='visible':expect(r).to_have_count(args[0],timeout=900);asserted=True
                    elif op=='row':
                        idx,title,sev,state=args
                        text(r.nth(idx),'name',title);text(r.nth(idx),'severity',sev);text(r.nth(idx),'status',state);asserted=True
                    else:raise ValueError('Unsupported test step')
                if not asserted:raise ValueError('Missing assertion')
            run('Peer: '+str(item.get('name','case'))[:75] if isinstance(item,dict) else 'Invalid probe',probe)
        return results
    for name,fn in [('Blank title',initial),('Creation',create),('Reopen',reopen),('Combined filters',filters),('Persistence',persist),('Duplicates',duplicates),('Plain text',literal)]:run(name,fn)
    run('Phone layout',phone,390)
    return results
