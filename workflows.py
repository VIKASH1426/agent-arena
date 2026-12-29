"""Operator-mediated workflow builds. Never dispatch, accept or retry a Studio job automatically."""
import argparse, http.client, json, os, re, sqlite3, subprocess, sys, tempfile, time, webbrowser
from contextlib import closing, contextmanager
from pathlib import Path
from arena import HOME, accounts, digest, doctor, evaluate, read, report, require, resolve, write

CLAUDE = Path.home()/'.claude'
STUDIO = Path.home()/'VikashStudio6'/'VikashStudio6'
RUNS = HOME/'workflow-runs'
FILES = ['workflows.py','arena.py','checks.py','browser_worker.py']
TASK = ('Work only in this project. Deliver index.html in the root, under 55 KB. '
        'Keep workflow notes and local tests separate from the deliverable. No network research, '
        'package installs, publishing or external project access. Follow all approval gates.\n')
TEAM = ('Use the installed Claude engineering workflow for a new project, including planning, '
        'founder approvals, dispatch, risk lanes, agents, wf.py and automated checks through close. '
        'Plan one small story if appropriate. Ask before local checkpoint commits. '
        'The single-file brief governs the stack. Stop on conflicts.\n')

def fingerprint():
    return {f:digest((HOME/f).read_bytes()) for f in FILES}

def wf(root, script, action):
    subprocess.run([sys.executable,'-I','-B',str(CLAUDE/'scripts'/script),action],
                   cwd=root,check=True,timeout=45)

@contextmanager
def server(data):
    python = subprocess.check_output(['uv','python','find','--offline','>=3.12'],text=True).strip()
    env = dict(os.environ,VIKASH_HOME=str(data.resolve()),VIKASH_PORT='0')
    with subprocess.Popen([python,'-B',str(STUDIO/'studio.py'),'--no-browser'],cwd=STUDIO,
                          env=env,stdout=subprocess.PIPE,text=True) as proc:
        try:
            url = proc.stdout.readline().strip()
            require(re.fullmatch(r'http://127\.0\.0\.1:\d+/',url),'Studio 6 failed to start')
            with closing(http.client.HTTPConnection(url.split('/')[2],timeout=10)) as conn:
                def request(op=None,**fields):
                    if op is None:
                        conn.request('GET','/')
                    else:
                        conn.request('POST','/api',json.dumps(dict(op=op,**fields)),
                                     {'Origin':url[:-1],'X-Studio':nonce,'Content-Type':'application/json'})
                    response = conn.getresponse()
                    body = response.read().decode()
                    require(response.status==200,'Studio rejected '+str(op))
                    return json.loads(body) if op else body
                nonce = re.search(r'<script nonce="([a-f0-9]+)">',request())[1]
                yield url,request
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=10)

def provision(data,goal):
    require(not data.exists() and len(goal)<=5000,'Need fresh Studio home and goal <=5000 characters')
    with server(data) as (_,api):
        project = api('create',name='Arena Signal Desk')
        api('add',id=project,title=goal,role='Lead',deps=[],kind='Build',criteria='')
        state = api('state',id=project)
        task, = state['tasks']
        require(state['runs']==0 and state['limit']==1 and task['state']=='Backlog'
                and goal in api('prompt',id=project,task=task['id']),'Unexpected Studio task')
        return project,task['id']

def prepare(folder,base):
    brief = read(HOME/'PROJECT.md')
    require(brief.strip() and len(TASK+brief)<=5000,'Check brief length')
    for rel in ['CLAUDE.md','skills/dispatch/SKILL.md','agents/messi.md','scripts/checks.py','scripts/wf.py']:
        require((CLAUDE/rel).is_file(),'Missing Claude component '+rel)
    folder.mkdir(parents=True)
    c = Path(tempfile.mkdtemp(prefix='arena-claude-',dir=base))
    s = Path(tempfile.mkdtemp(prefix='arena-studio-',dir=base))/'data'
    subprocess.run(['git','init','-q'],cwd=c,check=True)
    wf(c,'wf.py','validate')
    project,task = provision(s,TASK+brief)
    write(folder/'brief.md',brief)
    write(folder/'match.json',json.dumps(dict(claude=str(c),studio=str(s),project=project,task=task,
          brief=digest(brief.encode()),sources=fingerprint()),indent=2))

def submission(root):
    f = root/'index.html'
    require(f.is_file() and not f.is_symlink() and f.resolve().parent==root.resolve()
            and 20<f.stat().st_size<=55000,'Expected root index.html, 21-55000 bytes')
    return f.read_bytes()

def claude_build(root):
    state = json.loads(read(root/'docs/.workflow/state.json'))
    require(state['status']=='idle' and state['history'],'Claude needs a closed story')
    wf(root,'wf.py','validate')
    wf(root,'checks.py','status')
    last = state['history'][-1]
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=root,timeout=15)
    verification = json.loads(read(root/'docs/.workflow/verification.json'))
    require(verification['story']==last['story']==state['last_verified']['story']
            and verification['fingerprint']==state['last_verified']['fingerprint']
            and 'messi' in last['agents'] and last['lane'] in ('low','normal','high'),
            'Missing matching Claude workflow evidence')
    require(re.fullmatch('[0-9a-f]{4,64}',last['commit']) and
            git('rev-parse','HEAD').strip()==git('rev-parse',last['commit']+'^{commit}').strip(),
            'Claude checkpoint changed')
    code = submission(root)
    require(git('show','HEAD:index.html').replace(b'\r\n',b'\n')==code.replace(b'\r\n',b'\n'),
            'Claude file differs from checkpoint')
    return code,dict(history=state['history'],verified=state['last_verified'],
                     checks=[(c['name'],c['status']) for c in verification['checks']])

def studio_build(m,goal):
    data = Path(m['studio'])
    with closing(sqlite3.connect((data/'studio.db').as_uri()+'?mode=ro',uri=True)) as db:
        p = json.loads(db.execute('SELECT value FROM projects WHERE id=?',(m['project'],)).fetchone()[0])
        jobs = db.execute("SELECT state FROM jobs WHERE project=? AND task=? AND action='run'",
                          (m['project'],m['task'])).fetchall()
    t, = p['tasks']
    root = data/'Projects'/m['project']
    require(t['id']==m['task'] and t['title']==goal and t['kind']=='Build' and not t['criteria']
            and Path(p['root'])==root and not p['linked'] and not p['notes'] and not p.get('rules')
            and p['runs']==1 and jobs==[('Review',)]
            and t['state']=='Done' and t['result'] and (t['gate']=='Pass' or
            (t['gate']=='Partial' and t.get('evidence','').strip())),'Need original Studio build, review and acceptance')
    code = submission(root)
    require(t['stamp'].get('index.html')==digest(code),'Studio file changed after checks')
    return code,dict(project=p['id'],usage=p['usage'],**{k:t.get(k) for k in
                 ('id','role','elapsed','gate','report','evidence','result')})

def score(folder,m,brief):
    builds = [claude_build(Path(m['claude'])),studio_build(m,TASK+brief)]
    st = dict(status='Workflow builds complete · independent tests only',brief=m['brief'],entries={})
    for i,((code,evidence),author,mode) in enumerate(zip(builds,['Claude','Codex'],
            ['Claude engineering workflow','Vikash Studio 6 workflow']),1):
        key = 'entry-'+str(i)
        d = folder/key
        d.mkdir(exist_ok=True)
        f = d/'index.html'
        if not f.exists():
            with f.open('xb') as out:
                out.write(code)
        require(f.read_bytes()==code,'Frozen submission changed')
        st['entries'][key] = dict(author=author,mode=mode,hash=digest(code),build_stats=evidence)
    for key,t in st['entries'].items():
        f = folder/key/'index.html'
        t['tests'] = evaluate(f)
        require(len(t['tests'])==8 and digest(f.read_bytes())==t['hash'],'Incomplete or changed')
    write(folder/'state.json',json.dumps(st,indent=2))
    report(folder,st)
    print(folder/'results.html')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['prepare','claude','studio','score'])
    parser.add_argument('id',nargs='?')
    a = parser.parse_args()
    if a.action=='prepare':
        doctor()
        folder = RUNS/time.strftime('%Y%m%d-%H%M%S')
        prepare(folder,Path.home())
        print('Prepared, no model calls. Match ID',folder.name)
        return
    require(re.fullmatch(r'\d{8}-\d{6}',a.id or ''),'Supply match ID')
    folder = RUNS/a.id
    m = json.loads(read(folder/'match.json'))
    brief = read(folder/'brief.md')
    require(m['brief']==digest(brief.encode()) and m['sources']==fingerprint(),'Match inputs changed')
    require(not (folder/'state.json').exists(),'Already scored')
    lock = folder/'active.lock'
    with lock.open('x') as out:
        out.write(str(os.getpid()))
    try:
        if a.action=='score':
            score(folder,m,brief)
            return
        accounts()
        if a.action=='claude':
            root = Path(m['claude'])
            require(list(root.iterdir())==[root/'.git'],'Already started. Resume interactively in '+str(root))
            print('Interactive Claude workflow in',root)
            require(input('Multiple calls possible. Type RUN to launch Claude: ')=='RUN','Cancelled')
            subprocess.run(resolve('Claude')+[TEAM+TASK+brief],cwd=root,check=True)
        else:
            with server(Path(m['studio'])) as (url,api):
                p = api('state',id=m['project'])
                require(p['tasks'][0]['title']==TASK+brief,'Studio goal changed')
                print('Studio 6:',url,'Run consumes Codex usage. Review and accept before closing.')
                webbrowser.open(url)
                while True:
                    input('When finished, close the dashboard tab and press Enter here: ')
                    if not api('state',id=m['project'])['busy']:
                        break
                    print('Studio is still busy.')
    finally:
        lock.unlink(missing_ok=True)

if __name__=='__main__':
    try:
        main()
    except (Exception,KeyboardInterrupt) as ex:
        sys.exit('Stopped: '+(str(ex) or 'interrupted'))
