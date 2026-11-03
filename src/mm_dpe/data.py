"""Local recording-manifest checks; never discovers or downloads datasets."""
from pathlib import Path
import json
import shutil
import subprocess
from .io import safe_id, sha256, write_new


def prepare_manifest(source, output, inspect_media=False):
    source=Path(source)
    if source.resolve()==Path(output).resolve():raise ValueError('Input and output must differ')
    rows=json.loads(source.read_text(encoding='utf-8'))
    if not isinstance(rows,list) or not rows:raise ValueError('Provide a nonempty JSON list')
    ids=set();result=[]
    for row in rows:
        required={'recording_id','audio','video','visual_condition','split'}
        if set(row)!=required:raise ValueError('Use exactly the five documented manifest fields')
        sid=safe_id(row['recording_id'])
        if sid in ids:raise ValueError('Duplicate recording ID: '+sid)
        ids.add(sid)
        if row['visual_condition'] not in {'official_boxes','automatic_tracks'}:
            raise ValueError('Choose official_boxes or automatic_tracks explicitly')
        if row['split'] not in {'train','dev','test_few','test_many','custom'}:
            raise ValueError('Unrecognized split')
        item=dict(row)
        for name in ['audio','video']:
            p=Path(row[name]);p=p if p.is_absolute() else source.parent/p
            if not p.is_file():raise FileNotFoundError(str(p))
            item[name]=str(p.resolve());item[name+'_bytes']=p.stat().st_size
            if inspect_media:
                probe=shutil.which('ffprobe')
                if not probe:raise RuntimeError('ffprobe is required for --inspect-media')
                proc=subprocess.run([probe,'-v','error','-show_streams','-show_format','-of','json',str(p)],capture_output=True,text=True,check=True,timeout=90)
                media=json.loads(proc.stdout);item[name+'_probe']=media
                streams=[s for s in media.get('streams',[]) if s.get('codec_type')==name]
                if not streams:raise ValueError(f'No {name} stream in {p.name}')
                if name=='audio' and (streams[0].get('sample_rate')!='16000' or streams[0].get('channels')!=1):
                    raise ValueError('Editor feature extraction expects prepared 16 kHz mono audio')
        result.append(item)
    write_new(output,json.dumps({'recordings':result,'source_manifest_sha256':sha256(source),'reference_read':False,'media_decoded':False},indent=2)+'\n')
    return {'recordings':len(result),'output':str(output),'inspect_media':inspect_media}

