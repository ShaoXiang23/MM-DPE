"""Command-line entry points. Import PyTorch only for neural inference."""
import argparse
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(prog='mm-dpe',description='MM-DPE inference components and local demonstrations')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('demo',help='Create a synthetic, weights-free local action demo')
    p.add_argument('--output',required=True,type=Path)
    p=sub.add_parser('validate-inputs',help='Validate a precomputed Editor package')
    p.add_argument('--features',required=True,type=Path);p.add_argument('--metadata',required=True,type=Path)
    p=sub.add_parser('prepare-manifest',help='Check local data paths and optional media properties')
    p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path)
    p.add_argument('--inspect-media',action='store_true')
    p=sub.add_parser('infer',help='Run the actual frozen Editor on a local feature package')
    p.add_argument('--features',required=True,type=Path);p.add_argument('--metadata',required=True,type=Path)
    p.add_argument('--scheme',required=True,type=Path);p.add_argument('--checkpoint-root',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path);p.add_argument('--device',default='cpu')
    p.add_argument('--batch-centers',default=24,type=int)
    args=parser.parse_args()
    if args.command=='demo':
        from .demo import make_demo
        result=make_demo(args.output)
    elif args.command=='validate-inputs':
        from .inputs import load_package,validate_arrays
        arrays,meta=load_package(args.features,args.metadata)
        result=validate_arrays(arrays,meta)
    elif args.command=='prepare-manifest':
        from .data import prepare_manifest
        result=prepare_manifest(args.input,args.output,args.inspect_media)
    else:
        from .inference import infer
        scheme=json.loads(args.scheme.read_text(encoding='utf-8'))
        if scheme['decoder']!='msdwild_capacity3':raise ValueError('Unsupported decoder')
        model=scheme['models']['Editor'];root=args.checkpoint_root.resolve()
        checkpoint=(root/model['path']).resolve()
        if not checkpoint.is_relative_to(root):raise ValueError('Checkpoint path escapes the supplied root')
        result=infer(args.features,args.metadata,checkpoint,model['sha256'],args.output,args.device,args.batch_centers)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()

