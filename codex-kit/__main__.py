"""Bootstraps this kit from a directory or a Python executable ZIP."""
from pathlib import Path
import argparse, hashlib, os, re, shutil, subprocess, sys, tempfile, zipfile

os.umask(0o077)
home = Path.home()
base = home/'.local/share/codex-kit'
bins = home/'.local/bin'
skills = home/'.agents/skills'
codex = Path(os.getenv('CODEX_HOME') or home/'.codex')
doc = codex/'AGENTS.md'
components = ('wiki','graph','matt','ponytail')
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('action',nargs='?',default='install',choices=['install','enable','disable','remove','status','verify'])
p.add_argument('components',nargs='*')
a = p.parse_args()
if set(a.components)-set(components):
    p.error('Componentes: '+' '.join(components))

def digest(folder):
    h = hashlib.sha256()
    for f in sorted(folder.rglob('*')):
        if f.is_file():
            h.update(str(f.relative_to(folder)).encode()+b'\0'+hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()

def links(folder):
    targets = {skills/d.name:d for d in (folder/'skills').iterdir() if d.is_dir()}
    for cmd in ['cxwiki','cxgraph']:
        if (folder/cmd).exists():
            targets[bins/cmd] = folder/cmd
    if folder.name=='graph':
        targets[bins/'graphify'] = folder/'venv/bin/graphify'
    return targets

def prepare_graph(folder,source):
    venv = folder/'venv'
    python = venv/'bin/python'
    lock = source/'requirements.txt'
    marker = folder/'lock.sha256'
    stamp = hashlib.sha256(lock.read_bytes()).hexdigest()
    if marker.exists() and marker.read_text()==stamp and (venv/'bin/graphify').is_file() and python.exists():
        return
    if shutil.which('uv'):
        if not python.exists():
            subprocess.run(['uv','venv','--no-project','--python',sys.executable,str(venv)],check=True)
        cmd = ['uv','pip','install','--python',str(python)]
    else:
        subprocess.run([sys.executable,'-m','venv',str(venv)],check=True)
        cmd = [str(python),'-m','pip','install']
    subprocess.run(cmd+['--index-url','https://pypi.org/simple','--only-binary',':all:',
                         '--require-hashes','-r',str(lock)],check=True)
    subprocess.run([venv/'bin/graphify','--version'],check=True)
    marker.write_text(stamp)

def edit_doc(name,guidance):
    if doc.is_symlink():
        sys.exit(f'Revisa el enlace {doc} antes de editarlo.')
    old = doc.read_bytes().decode() if doc.exists() else ''
    start,end = f'<!-- codex-kit/{name} -->',f'<!-- /codex-kit/{name} -->'
    if old.count(start)!=old.count(end) or old.count(start)>1:
        sys.exit(f'Revisa los marcadores de {name} en {doc}')
    block = f'{start}\n{guidance}\n{end}\n' if guidance else ''
    if start in old:
        new = re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\r?\n?',lambda m:block,old,flags=re.S)
    else:
        new = old+('\n' if block and old and not old.endswith('\n') else '')+block
    if block and start not in old:
        for after in components[components.index(name)+1:]:
            anchor = f'<!-- codex-kit/{after} -->'
            if anchor in old:
                new = old.replace(anchor,block+anchor,1)
                break
    if old!=new:
        doc.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=doc.parent,mode='w',delete=False) as f:
            f.write(new)
        if doc.exists():
            shutil.copymode(doc,f.name)
        os.replace(f.name,doc)

def apply(name,source):
    folder = base/name
    owned = folder/'.managed'
    off = base/(name+'.off')
    if folder.is_symlink() or owned.is_symlink() or (folder.exists() and not owned.is_file()):
        sys.exit(f'Ruta ajena al kit: {folder}')
    if a.action=='status':
        print(name, 'desactivado' if off.exists() else 'instalado' if owned.exists() else 'ausente')
        return
    if a.action=='install' and off.exists():
        print(name,'omitido por preferencia')
        return
    active = a.action in ('install','enable')
    old = links(folder) if (folder/'skills').is_dir() else {}
    wanted = {k:folder/v.relative_to(source) for k,v in links(source).items()} if active else {}
    for link in wanted:
        if os.path.lexists(link) and (not link.is_symlink() or link.readlink()!=wanted[link]):
            sys.exit(f'Conflicto, se conserva {link}')
        if link.parent==skills and (codex/'skills'/link.name).exists():
            sys.exit(f'Skill ya existente en {codex}/skills/{link.name}')
    if active and name=='graph' and sys.version_info[:2] not in [(3,12),(3,13),(3,14)]:
        sys.exit('Usa Python 3.12 a 3.14 para este conjunto de dependencias.')
    base.mkdir(parents=True,exist_ok=True)
    if active:
        folder.mkdir(exist_ok=True)
        if not owned.exists():
            owned.touch()
        if name=='graph':
            prepare_graph(folder,source)
        for src in source.iterdir():
            dst = folder/src.name
            if src.is_dir():
                if dst.exists() and digest(dst)==digest(src):
                    continue
                if dst.exists():
                    shutil.copytree(dst,Path(tempfile.mkdtemp(dir=base,prefix='backup-'))/name)
                    shutil.rmtree(dst)
                shutil.copytree(src,dst)
            elif not dst.exists() or dst.read_bytes()!=src.read_bytes():
                shutil.copyfile(src,dst)
                dst.chmod(0o700 if src.name in ('cxwiki','cxgraph') else 0o600)
        for link,target in wanted.items():
            link.parent.mkdir(parents=True,exist_ok=True)
            if not link.is_symlink():
                link.symlink_to(target)
        off.unlink(missing_ok=True)
    else:
        off.touch()
    for link,target in old.items():
        if link not in wanted and link.is_symlink() and link.readlink()==target:
            link.unlink()
    edit_doc(name,(source/'instructions').read_text().strip() if active else '')
    if a.action=='remove' and owned.exists():
        shutil.rmtree(folder)
    print(name,a.action)

if (codex/'AGENTS.override.md').exists():
    print('Aviso: AGENTS.override.md puede ocultar AGENTS.md.',file=sys.stderr)
with tempfile.TemporaryDirectory() as tmp:
    src = Path(__file__).resolve().parent
    if zipfile.is_zipfile(sys.argv[0]):
        with zipfile.ZipFile(sys.argv[0]) as z:
            z.extractall(tmp)
        src = Path(tmp)
    if a.action=='verify':
        os.environ['PATH']=str(bins)+os.pathsep+os.environ['PATH']
        sys.exit(subprocess.call([sys.executable,str(src/'verify.py')]))
    for name in a.components or components:
        apply(name,src/name)
