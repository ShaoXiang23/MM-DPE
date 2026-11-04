const $=id=>document.getElementById(id);
const examples={keep:{sid:'01137',core:[65.402,66.791],primary:5.208801729014665,dpe:3.288318997403576,color:'#A56BB7'},add:{sid:'02731',core:[81.704,83.299],primary:19.41935355227214,dpe:8.725648541404956,color:'#229C73'},remove:{sid:'02036',core:[34.093,34.680],primary:9.684819155956383,dpe:5.477170599880589,color:'#FF0000'}};
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;let animate=!reduced;
function syncAnimations(){document.querySelectorAll('.animated').forEach(im=>im.src=animate?im.dataset.gif:im.dataset.still);$('toggle-animations').textContent=animate?'Pause animations Ⅱ':'Play animations ▷';$('toggle-animations').setAttribute('aria-pressed',String(animate));}
$('toggle-animations').addEventListener('click',()=>{animate=!animate;syncAnimations();});if(reduced)syncAnimations();
const dialog=$('clip-dialog'),clip=$('clip-video');
document.querySelectorAll('[data-play]').forEach(b=>b.addEventListener('click',()=>{clip.pause();clip.src='assets/v2/'+b.dataset.play+'.mp4';$('clip-title').textContent=b.dataset.title;dialog.showModal();clip.load();clip.play().catch(()=>{});}));
$('close-dialog').addEventListener('click',()=>dialog.close());dialog.addEventListener('close',()=>clip.pause());dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
const rv=$('recording-video'),canvas=$('recording-timeline'),ctx=canvas.getContext('2d'),overlay=$('face-overlay'),face=overlay.getContext('2d');let recordData=null;let selected='keep';let requestId=0;
async function selectRecording(key,seekToCore=false){const ticket=++requestId;selected=key;rv.pause();recordData=null;$('recording-select').value=key;$('recording-info').textContent='Loading recording metadata…';
  try{const response=await fetch('assets/v2/'+key+'-recording.json');if(!response.ok)throw Error('metadata');const data=await response.json();if(ticket!==requestId)return;recordData=data;const e=examples[key];
    const reduction = (e.primary - e.dpe).toFixed(4);
    $('recording-info').textContent = `MSDWild ${e.sid} · Complete recording ${data.duration.toFixed(2)} s · Recording DER ${e.primary.toFixed(4)} → ${e.dpe.toFixed(4)} · DER reduction ${reduction}`;
    $('recording-seek').max=String(data.duration);$('recording-seek').value='0';rv.poster='assets/v2/'+key+'-context.jpg';rv.src='assets/v2/'+key+'-recording.mp4';rv.load();rv.setAttribute('aria-label',`Complete MSDWild recording ${e.sid} with official face boxes`);
    if(seekToCore){const target=(e.core[0]+e.core[1])/2;rv.addEventListener('loadedmetadata',()=>{if(ticket===requestId)rv.currentTime=target;},{once:true});}
    draw();
  }catch{if(ticket===requestId)$('recording-info').textContent='The recording could not be loaded. Please open the page with the local preview server.';}
}
function draw(){if(!recordData)return;const data=recordData,t=rv.currentTime||0,ms=t*1000,sp=data.speakers,n=sp.length;canvas.height=3*(n*18+32)+38;ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);
  const left=150,right=1080,width=right-left,xx=sec=>left+sec/data.duration*width;const yStep=n*18+32,accent=examples[selected].color;const colorMap=Object.fromEntries(sp.map(s=>[s.id,s.color]));
  ['primary','dpe','ground_truth'].forEach((key,g)=>{const y0=20+g*yStep;ctx.fillStyle='#293A4A';ctx.font=(g===1?'bold ':'')+'18px Segoe UI';ctx.fillText(['Primary','MM-DPE','Reference'][g],12,y0+20);ctx.fillStyle=accent+'18';ctx.fillRect(xx(data.core[0]/1000),y0-4,Math.max(3,xx(data.core[1]/1000)-xx(data.core[0]/1000)),n*18+2);
    sp.forEach((s,i)=>{const y=y0+i*18;ctx.fillStyle='#F2F5F8';ctx.fillRect(left,y,width,11);ctx.fillStyle='#68788A';ctx.font='12px Segoe UI';ctx.fillText(s.label,119,y+10);ctx.fillStyle=s.color;data[key].filter(r=>r.speaker===s.id).forEach(r=>ctx.fillRect(xx(r.start/1000),y,Math.max(.6,(r.end-r.start)/1000/data.duration*width),11));});
    ctx.strokeStyle='#293A4A';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(xx(t),y0-5);ctx.lineTo(xx(t),y0+n*18);ctx.stroke();
  });ctx.fillStyle='#68788A';ctx.font='12px Segoe UI';for(let i=0;i<=5;i++){const tm=data.duration*i/5;ctx.fillText(tm.toFixed(1)+'s',xx(tm)-16,canvas.height-6);}
  $('recording-seek').value=String(t);$('recording-time').textContent=t.toFixed(2)+' s';
  face.clearRect(0,0,overlay.width,overlay.height);const [sw,sh]=data.video_meta.size,frame=Math.floor(t*data.video_meta.fps);const boxes=data.boxes[String(frame)]||[];
  for(const [track,x1,y1,x2,y2] of boxes){const sid=data.box_speakers[String(track)],speaker=sp.find(s=>s.id===sid);const color=speaker?.color||'#68788A',label=speaker?.label||'F'+track;const x=x1/sw*1000,y=y1/sh*563,w=(x2-x1)/sw*1000,h=(y2-y1)/sh*563;face.strokeStyle=color;face.lineWidth=2.5;face.strokeRect(x,y,w,h);face.fillStyle=color;face.fillRect(x,Math.max(0,y-25),38,25);face.fillStyle='#fff';face.font='bold 18px Segoe UI';face.fillText(label,x+5,Math.max(0,y-25)+19);}
}
rv.addEventListener('timeupdate',draw);rv.addEventListener('seeked',draw);rv.addEventListener('loadeddata',draw);rv.addEventListener('error',()=>{if(recordData)$('recording-info').textContent='The video could not be loaded. Check the local preview server.';});
function animationFrame(){if(!rv.paused&&!rv.ended)draw();requestAnimationFrame(animationFrame);}requestAnimationFrame(animationFrame);
$('recording-select').addEventListener('change',e=>selectRecording(e.target.value));$('recording-core').addEventListener('click',()=>{if(recordData){rv.pause();rv.currentTime=(recordData.core[0]+recordData.core[1])/2000;}});
$('recording-start').addEventListener('click',()=>{if(recordData){rv.currentTime=0;rv.play().catch(()=>{});}});
$('recording-seek').addEventListener('input',e=>{if(recordData)rv.currentTime=Number(e.target.value);});canvas.addEventListener('click',e=>{if(!recordData)return;const r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*canvas.width;rv.currentTime=Math.max(0,Math.min(recordData.duration,(x-150)/(1080-150)*recordData.duration));});
document.querySelectorAll('[data-recording]').forEach(b=>b.addEventListener('click',()=>{selectRecording(b.dataset.recording,true);$('full-recording').scrollIntoView({behavior:'auto',block:'start'});}));
selectRecording('keep');
