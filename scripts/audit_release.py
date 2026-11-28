"""Fail closed on non-allowlisted deliverables and accidental private payloads."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
ALLOWED_ROOT={'README.md','README.zh-CN.md','LICENSE','THIRD_PARTY.md','CHANGELOG.md',
              'pyproject.toml','requirements.txt','requirements-inference.txt','requirements-visuals.txt',
              '.gitignore','.gitattributes','RELEASE_MANIFEST.json'}
ALLOWED_DIRS={'src','tests','docs','configs','scripts','examples','assets'}
ALLOWED_EXT={'.py','.md','.json','.svg','.gif','.png','.pdf'}
ASSETS={'overview.svg','data-pipeline.svg','actions.gif','actions.png',
        'method.png','results-ref-vad.png','results-system-vad.png',
        'results-ref-vad.pdf','results-system-vad.pdf'}
APPROVED_AUTHOR_FIGURES={
    'method.png':'65f92b84692485db809b23e2887421b9e7e14720c3541ad966622f1a2de07f8b',
    'results-ref-vad.png':'dd1d959cc9078ede8e53a9d81cd0655eab887c97b310e30ed4dadc7b327f8945',
    'results-system-vad.png':'347df37c746600e931f57cde4a6dcec0a9eb116f0c7c17c0a088349fbc945b78',
    'results-ref-vad.pdf':'5d3c6a36e4435c2a817224d5474dd55cd2eea7cb3631d331e88c164b35dccf37',
    'results-system-vad.pdf':'a0d210ec194b359a0296a99a25b70f9faa59e5dfba7a547850f8e0aaba768fcb',
}
EXCLUDED_DIRS={'.git','__pycache__','.pytest_cache','.venv','outputs','build','dist'}
FORBIDDEN_EXT={'.pt','.pth','.onnx','.safetensors','.npz','.npy','.wav','.flac','.mp4','.mp3',
               '.rttm','.uem','.htk','.tar','.gz','.zip','.7z','.key','.pem','.h5','.hdf5'}
SECRET_PATTERNS=[r'gh[pousr]_[A-Za-z0-9]{20,}',r'github_pat_[A-Za-z0-9_]{20,}',
                 r'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',
                 r'(?i)(?:password|passwd|api_key|access_token)\s*=\s*[\"\'][^\"\']+[\"\']',
                 r'(?i)C:[/\\]Users[/\\]',r'/root/autodl-tmp/',r'(?i)seetacloud\.com']


def discover():
    result=[]
    generated=set()
    storage=ROOT/'project-page/MEDIA_STORAGE.json'
    if storage.exists():
        for item in json.loads(storage.read_text(encoding='utf-8'))['files']:
            name=item['path']
            if not re.fullmatch(r'assets/v2/(keep|add|remove)-(local|context|recording)\.(gif|mp4)',name):raise RuntimeError('Invalid generated media path')
            generated.add('project-page/'+name)
            p=ROOT/'project-page'/name
            if p.exists() and (p.stat().st_size!=item['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']):raise RuntimeError('Restored media differs: '+name)
    for path in ROOT.rglob('*'):
        rel=path.relative_to(ROOT)
        if any(p in EXCLUDED_DIRS or p.endswith('.egg-info') for p in rel.parts):continue
        if rel.as_posix() in generated:continue
        if path.is_file():result.append(path)
    return sorted(result)


def audit(check_git=False):
    files=discover();issues=[];manifest=[]
    page_root=ROOT/'project-page'
    page_manifest=page_root/'ASSET_MANIFEST.json'
    page_files={}
    if page_root.exists():
        if not page_manifest.is_file():raise RuntimeError('project-page: missing explicit allowlist')
        page_info=json.loads(page_manifest.read_text(encoding='utf-8'))
        page_files={r['path']:r for r in page_info['files']}
        if len(page_files)!=len(page_info['files']):raise RuntimeError('project-page: duplicate allowlist path')
        if any(Path(n).is_absolute() or '..' in Path(n).parts for n in page_files):raise RuntimeError('project-page: unsafe allowlist path')
        found={p.relative_to(page_root).as_posix() for p in files if p.is_relative_to(page_root)}
        if found!=set(page_files)|{'ASSET_MANIFEST.json'}:raise RuntimeError('project-page: files differ from explicit allowlist')
    for path in files:
        rel=path.relative_to(ROOT);name=rel.as_posix()
        if path.is_symlink():issues.append(name+': symlink')
        is_page=rel.parts[0]=='project-page'
        data=path.read_bytes()
        if is_page:
            page_name=path.relative_to(page_root).as_posix()
            if page_name!='ASSET_MANIFEST.json':
                expected=page_files[page_name]
                if len(data)!=expected['bytes'] or hashlib.sha256(data).hexdigest()!=expected['sha256']:
                    issues.append(name+': differs from curated project-page bytes')
            allowed={'.html','.css','.js','.mjs','.json','.md','.txt','.svg','.png','.jpg','.gif','.mp4','.part'}
            if path.suffix not in allowed and path.name not in {'.gitignore','.gitattributes','.nojekyll'}:issues.append(name+': unsupported project-page asset')
            if len(data)>25*1024*1024:issues.append(name+': oversized project-page file')
        elif len(rel.parts)==1:
            if name not in ALLOWED_ROOT:issues.append(name+': unapproved root file')
        elif rel.parts[0] not in ALLOWED_DIRS or path.suffix not in ALLOWED_EXT:
            issues.append(name+': unapproved file type or directory')
        if path.suffix in FORBIDDEN_EXT and not (is_page and path.suffix=='.mp4'):issues.append(name+': excluded data/weight extension')
        if rel.parts[0]=='assets' and (len(rel.parts)!=2 or path.name not in ASSETS):issues.append(name+': unapproved asset')
        if path.suffix=='.pdf' and name not in {'assets/results-ref-vad.pdf','assets/results-system-vad.pdf'}:
            issues.append(name+': unapproved PDF')
        if not is_page and path.stat().st_size>2*1024*1024:issues.append(name+': unexpected large file')
        if rel.parts[0]=='assets' and path.name in APPROVED_AUTHOR_FIGURES:
            if hashlib.sha256(data).hexdigest()!=APPROVED_AUTHOR_FIGURES[path.name]:
                issues.append(name+': approved manuscript figure bytes changed')
        if path.suffix not in {'.gif','.png','.jpg','.mp4','.part','.pdf'}:
            text=data.decode('utf-8')
            # Do not match the scanner's own detection patterns.
            if path.name!='audit_release.py':
                for pattern in SECRET_PATTERNS:
                    if re.search(pattern,text):issues.append(name+': private-path or credential signature')
            if path.suffix=='.py':
                tree=ast.parse(text)
                for node in ast.walk(tree):
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and (node.name.startswith(('train_','fit_')) or node.name in {'objective','backward'}):issues.append(name+': training function')
                    if isinstance(node,ast.Call):
                        fn=ast.unparse(node.func)
                        if any(x in fn for x in ['optim.Adam','optim.SGD','backward','lr_scheduler']):issues.append(name+': training operation')
            if path.suffix=='.md':
                for target in re.findall(r'\]\(([^)]+)\)',text):
                    if target.startswith(('https://','http://','#','mailto:')):continue
                    local=target.split('#')[0]
                    if local and not (path.parent/local).exists():issues.append(name+': broken local link '+target)
        if name!='RELEASE_MANIFEST.json':manifest.append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    if check_git:
        proc=subprocess.run(['git','ls-files','-z'],cwd=ROOT,capture_output=True,check=True)
        tracked={v.decode() for v in proc.stdout.split(b'\0') if v}
        expected={p.relative_to(ROOT).as_posix() for p in files}
        if tracked!=expected:issues.append('Git index does not exactly match audited allowlist')
        stage=subprocess.run(['git','ls-files','--stage','-z'],cwd=ROOT,capture_output=True,check=True)
        for row in stage.stdout.split(b'\0'):
            if not row:continue
            info,name=row.split(b'\t',1);blob=info.split()[1].decode();name=name.decode()
            data=(ROOT/name).read_bytes()
            actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            if actual!=blob:issues.append(name+': Git index differs from audited working bytes')
    if issues:raise RuntimeError('\n'.join(issues))
    return {'passed':True,'file_count':len(files),'payload_bytes':sum(p['bytes'] for p in manifest),
            'training_code':False,'datasets':False,'checkpoints':False,'real_media':bool(page_files),
            'standalone_dataset_media':bool(page_files),'manuscript_figure_with_example_frame':True,
            'project_page':bool(page_files),'media_scope':'Three selected SD_demo recordings and derived presentation clips only' if page_files else 'Approved manuscript figures only','files':manifest}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--write-manifest',action='store_true');parser.add_argument('--check-git',action='store_true');args=parser.parse_args()
    try:
        report=audit(args.check_git)
        if args.write_manifest:(ROOT/'RELEASE_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
        print(json.dumps({k:v for k,v in report.items() if k!='files'},indent=2))
    except Exception as error:
        print(str(error),file=sys.stderr);raise SystemExit(1)

