// A small ZIP writer for the already compressed GIF/MP4 assets. No dependency,
// extra archive in Git, third-party request, or upload is required.
const encoder = new TextEncoder();
const crcTable = Uint32Array.from({length:256}, (_,n) => {
  let c=n; for(let k=0;k<8;k++) c=(c&1)?0xedb88320^(c>>>1):c>>>1;
  return c>>>0;
});
function crc32(bytes) { let c=0xffffffff; for(const b of bytes)c=crcTable[(c^b)&255]^(c>>>8); return (c^0xffffffff)>>>0; }
export function createStoredZip(entries) {
  if(entries.length>65535)throw Error('Too many files');
  const parts=[],directory=[]; let offset=0,centralSize=0;
  for(const {name,bytes} of entries) {
    const n=encoder.encode(name),crc=crc32(bytes),size=bytes.length;
    if(size>0xffffffff||offset>0xffffffff||n.length>65535)throw Error('Archive too large');
    const local=new Uint8Array(30+n.length),l=new DataView(local.buffer);
    l.setUint32(0,0x04034b50,true);l.setUint16(4,20,true);l.setUint16(6,0x800,true);
    l.setUint16(12,33,true);l.setUint32(14,crc,true);l.setUint32(18,size,true);l.setUint32(22,size,true);l.setUint16(26,n.length,true);local.set(n,30);
    const central=new Uint8Array(46+n.length),c=new DataView(central.buffer);
    c.setUint32(0,0x02014b50,true);c.setUint16(4,20,true);c.setUint16(6,20,true);c.setUint16(8,0x800,true);
    c.setUint16(14,33,true);c.setUint32(16,crc,true);c.setUint32(20,size,true);c.setUint32(24,size,true);c.setUint16(28,n.length,true);c.setUint32(42,offset,true);central.set(n,46);
    parts.push(local,bytes);directory.push(central);offset+=local.length+size;centralSize+=central.length;
  }
  const end=new Uint8Array(22),e=new DataView(end.buffer);
  e.setUint32(0,0x06054b50,true);e.setUint16(8,entries.length,true);e.setUint16(10,entries.length,true);e.setUint32(12,centralSize,true);e.setUint32(16,offset,true);
  return new Blob([...parts,...directory,end],{type:'application/zip'});
}
export const demoFiles = ['keep','add','remove'].flatMap(op=>['local','context'].flatMap(view=>['gif','mp4','jpg'].map(ext=>({url:`assets/v2/${op}-${view}.${ext}`,name:`${op}-${view}.${ext}`})))).concat([{url:'assets/v2/manifest.json',name:'manifest.json'},{url:'README.md',name:'README.md'}]);
if(typeof document!=='undefined') {
  const button=document.getElementById('download-assets'),status=document.getElementById('download-status');
  button?.addEventListener('click',async()=>{
    button.disabled=true;const entries=[];
    try {
      for(const file of demoFiles) {
        status.textContent=`Preparing download (${entries.length+1}/${demoFiles.length})…`;
        const response=await fetch(file.url,{cache:'force-cache'});if(!response.ok)throw Error('Asset unavailable');
        entries.push({name:file.name,bytes:new Uint8Array(await response.arrayBuffer())});
      }
      const zip=createStoredZip(entries),url=URL.createObjectURL(zip),a=document.createElement('a');
      a.href=url;a.download='mm-dpe-demo-assets.zip';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);
      status.textContent='Download ready. Full recordings are available separately in the viewer.';
    } catch {status.textContent='Could not prepare the archive. You can still download individual GIFs and MP4s above.';}
    finally {button.disabled=false;}
  });
}
