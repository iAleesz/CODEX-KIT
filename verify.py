"""Run in a disposable workspace after installation. Uses synthetic data only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import os, subprocess, shutil, json, collections

def run(root,*cmd,data=None,fail=False,env=None):
    r = subprocess.run(cmd, cwd=root, input=data, text=True, capture_output=True,timeout=90,env=env)
    if bool(r.returncode) != fail:
        raise AssertionError((cmd,r.stdout,r.stderr))
    return r.stdout+r.stderr

def discovery(root):
    # Keep HOME for ~/.agents/skills. Cloud can mount the CLI state read-only.
    with TemporaryDirectory(dir=root.parent) as state:
        check_skills(root, state)

def check_skills(root, state):
    server = subprocess.Popen(['codex','app-server'],cwd=root,stdin=subprocess.PIPE,
                              env=dict(os.environ, CODEX_HOME=state),
                              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    def call(method,params,i):
        server.stdin.write(json.dumps(dict(id=i,method=method,params=params))+'\n')
        server.stdin.flush()
        for line in server.stdout:
            event = json.loads(line)
            if event.get('id')==i:
                return event['result']
        raise RuntimeError(f'Sin respuesta de codex app-server al ejecutar {method}.')
    try:
        call('initialize',{'clientInfo':dict(name='verification',version='1.0')},1)
        server.stdin.write('{"method":"initialized"}\n')
        result = call('skills/list',dict(cwds=[str(root)],forceReload=True),2)['data'][0]
        counts = collections.Counter(s['name'] for s in result['skills'] if s['enabled'])
        expected = {s.parent.name for s in (Path.home()/'.local/share/codex-kit').glob('*/skills/*/SKILL.md')}
        assert len(expected)==30 and all(counts[n]==1 for n in expected), (expected-counts.keys(),result['errors'])
        print('Codex CLI con estado temporal:',len(expected),'skills sin duplicados. Errores:',len(result['errors']))
    finally:
        server.terminate()
        server.wait(timeout=5)

def bench(a,mode):
    t = perf_counter()
    report = run(a,'cxgraph',mode)
    print(mode,round(perf_counter()-t,3),'s',*(line for line in report.splitlines() if 'unchanged' in line or 'AST extraction on' in line))
    return report

scratch = Path('/workspace/scratch')
cloud_graphs = scratch/f'.codex-kit-{os.getuid()}'/'graphs'

def check_readonly_cache(project,home):
    if not os.access(scratch,os.W_OK|os.X_OK):
        return
    cache = home/'.cache'
    cache.mkdir(parents=True,mode=0o500)
    if os.access(cache,os.W_OK):
        return  # Privileged users can bypass directory mode bits.
    def graph(*args):
        return run(project,'cxgraph',*args,env=dict(os.environ,HOME=str(home)))
    assert not graph('refresh') and graph('status').strip()=='Sin grafo'
    graph('sync')
    path = Path(graph('status').strip())
    assert path.parent.parent==cloud_graphs and path.is_file()
    assert not cloud_graphs.parent.stat().st_mode & 0o077
    try:
        assert 'price.py:1' in graph('def','net_price')
        stamp = path.stat().st_mtime_ns
        assert '2 unchanged' in graph('refresh') and path.stat().st_mtime_ns==stamp
        print('Graphify OK. Caché alternativa con ~/.cache de solo lectura.')
    finally:
        shutil.rmtree(path.parent)

with TemporaryDirectory(dir=Path.cwd()) as temp:
    a,b,c = [Path(temp)/n for n in ['uno','dos','clon']]
    for repo in (a,b):
        repo.mkdir()
        run(repo,'git','init','-q')
    if shutil.which('codex'):
        discovery(a)
    (a/'price.py').write_text('def net_price(n):\n    return n * 2\n')
    (a/'checkout.py').write_text('from price import net_price\n\ndef total(n):\n    return net_price(n)\n')
    for i in range(38):
        (a/f'module{i}.py').write_text(''.join(f'def helper_{i}_{j}(n):\n    return n + {j}\n\n' for j in range(10)))
    (b/'price.py').write_text('def unrelated(n):\n    return n * 3\n')
    assert not run(a,'cxgraph','refresh') and 'Sin grafo' in run(a,'cxgraph','status')
    put = ('cxwiki','put','precios','price.py')
    run(a,*put,data='Calcular en céntimos para evitar errores de redondeo.')
    assert 'Sin cambios' in run(a,*put,data='Calcular en céntimos para evitar errores de redondeo.')
    run(a,*put,data='api_key=example',fail=True)
    run(a,'cxwiki','put','../invalid','x',data='x',fail=True)
    run(a,*put,data='Trabajar en céntimos. Revisado.')
    assert 'redondeo' not in run(a,'cxwiki','show','precios')
    (a/'.codex-wiki/link.md').symlink_to(a/'price.py')
    run(a,'cxwiki','put','link','x',data='blocked',fail=True)
    (a/'.codex-wiki/link.md').unlink()
    run(a,'cxwiki','put','cola','jobs.py',data='Dato no solicitado')
    assert 'no solicitado' not in run(a,'cxwiki','find','precios')
    assert not run(b,'cxwiki','find','precios')
    run(b,*put,data='Otra regla')
    assert 'Otra regla' not in run(a,'cxwiki','show','precios')
    run(a,'git','add','.codex-wiki','price.py','checkout.py')
    run(a,'git','-c','user.name=Fixture','-c','user.email=test@example.org','commit','-qm','fixture')
    run(b,'git','clone','-q',str(a),str(c))
    assert 'céntimos' in run(c,'cxwiki','find','precios')
    check_readonly_cache(c,Path(temp)/'home')
    if shutil.which('codex'):
        discovery(c)
    print('Wiki OK. Clon local, aislamiento, filtro, deduplicación y rutas.')
    assert '40 code files' in bench(a,'sync')
    ga = Path(run(a,'cxgraph','status').strip())
    initial = ga.stat().st_mtime_ns
    assert '40 unchanged' in bench(a,'sync') and ga.stat().st_mtime_ns==initial
    output = run(a,'cxgraph','callers','net_price')
    assert 'checkout.py:4' in output
    assert 'price.py:1' in run(a,'cxgraph','def','net_price')
    assert 'net_price' in run(a,'cxgraph','query','net_price')
    if os.environ.get('MEASURE_TOKENS'):
        import tiktoken
        enc = tiktoken.get_encoding('o200k_base')
        print('rg tokens',len(enc.encode(run(a,'rg','-n','net_price','-g','*.py'))))
        print('o200k_base',sum(len(enc.encode(f.read_text())) for f in a.glob('*.py')),len(enc.encode(output)),repr(output))
    (a/'module2.py').write_text('def revised(x):\n    return x + 2\n')
    assert '39 unchanged' in bench(a,'refresh')
    assert 'revised' in ga.read_text() and 'helper_2_0' not in ga.read_text()
    (a/'module2.py').unlink()
    assert '1 deleted' in bench(a,'refresh') and 'revised' not in ga.read_text()
    bench(b,'sync')
    gb = Path(run(b,'cxgraph','status').strip())
    assert ga!=gb and 'unrelated' not in ga.read_text() and 'net_price' not in gb.read_text()
    print('Graphify OK. Aislamiento, consultas, modificación y eliminación.')
    for cache in (ga.parent,gb.parent):
        if cache.parent in (Path.home()/'.cache/codex-kit/graphs',cloud_graphs):
            shutil.rmtree(cache)
