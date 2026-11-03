import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
export async function prepareMedia(root=here) {
  const manifest=JSON.parse(await fs.readFile(path.join(root,'MEDIA_STORAGE.json'),'utf8'));
  let restored=0;
  for(const item of manifest.files) {
    if(!/^assets\/v2\/(keep|add|remove)-(local|context|recording)\.(gif|mp4)$/.test(item.path))throw Error('Invalid media target');
    const target=path.join(root,item.path);
    let existing=null;try{existing=await fs.readFile(target);}catch(e){if(e.code!=='ENOENT')throw e;}
    if(existing){if(existing.length!==item.bytes||hash(existing)!==item.sha256)throw Error('Existing media differs: '+item.path);continue;}
    const chunks=[];
    for(const part of item.parts){
      if(!/^media-parts\/[a-z0-9.-]+\.part$/.test(part.path))throw Error('Invalid chunk path');
      const bytes=await fs.readFile(path.join(root,part.path));
      if(bytes.length!==part.bytes||hash(bytes)!==part.sha256)throw Error('Invalid media chunk: '+part.path);
      chunks.push(bytes);
    }
    const complete=Buffer.concat(chunks);
    if(complete.length!==item.bytes||hash(complete)!==item.sha256)throw Error('Reconstructed media differs: '+item.path);
    await fs.mkdir(path.dirname(target),{recursive:true});const temp=target+'.restore-'+process.pid+'.tmp';
    await fs.writeFile(temp,complete,{flag:'wx'});await fs.rename(temp,target);restored++;
  }
  return {verified:manifest.files.length,restored};
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url)console.log(JSON.stringify(await prepareMedia()));
