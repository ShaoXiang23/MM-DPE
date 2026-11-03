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
ALLOWED_EXT={'.py','.md','.json','.svg','.gif','.png'}
ASSETS={'overview.svg','data-pipeline.svg','actions.gif','actions.png',
        'method.png','results-ref-vad.png','results-system-vad.png'}
APPROVED_AUTHOR_FIGURES={
    'method.png':'65f92b84692485db809b23e2887421b9e7e14720c3541ad966622f1a2de07f8b',
    'results-ref-vad.png':'35d44a90fb6c8a7a382b2ba345d9bb989030001e1adf826bbe0072fcf6448b0e',
    'results-system-vad.png':'eee62b1916ef3b3bc9f90da105345217942226e6f1e9b53dca37961cd7f11742',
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
    for path in ROOT.rglob('*'):
        rel=path.relative_to(ROOT)
        if any(p in EXCLUDED_DIRS or p.endswith('.egg-info') for p in rel.parts):continue
        if path.is_file():result.append(path)
    return sorted(result)


def audit(check_git=False):
    files=discover();issues=[];manifest=[]
    for path in files:
        rel=path.relative_to(ROOT);name=rel.as_posix()
        if path.is_symlink():issues.append(name+': symlink')
        if len(rel.parts)==1:
            if name not in ALLOWED_ROOT:issues.append(name+': unapproved root file')
        elif rel.parts[0] not in ALLOWED_DIRS or path.suffix not in ALLOWED_EXT:
            issues.append(name+': unapproved file type or directory')
        if path.suffix in FORBIDDEN_EXT:issues.append(name+': excluded data/weight extension')
        if rel.parts[0]=='assets' and (len(rel.parts)!=2 or path.name not in ASSETS):issues.append(name+': unapproved asset')
        if path.stat().st_size>2*1024*1024:issues.append(name+': unexpected large file')
        data=path.read_bytes()
        if rel.parts[0]=='assets' and path.name in APPROVED_AUTHOR_FIGURES:
            if hashlib.sha256(data).hexdigest()!=APPROVED_AUTHOR_FIGURES[path.name]:
                issues.append(name+': approved manuscript figure bytes changed')
        if path.suffix not in {'.gif','.png'}:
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
            'training_code':False,'datasets':False,'checkpoints':False,
            'standalone_dataset_media':False,'manuscript_figure_with_example_frame':True,'files':manifest}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--write-manifest',action='store_true');parser.add_argument('--check-git',action='store_true');args=parser.parse_args()
    try:
        report=audit(args.check_git)
        if args.write_manifest:(ROOT/'RELEASE_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
        print(json.dumps({k:v for k,v in report.items() if k!='files'},indent=2))
    except Exception as error:
        print(str(error),file=sys.stderr);raise SystemExit(1)

