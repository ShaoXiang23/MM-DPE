"""Deterministic synthetic action illustration; no learned-model claims."""
from pathlib import Path
import html
import json
import numpy as np
from .io import rttm_text, write_new


def synthetic_case():
    edges=np.arange(61,dtype=np.int64)*1600
    draft=np.zeros((60,3),bool)
    draft[0:10,0]=True;draft[10:50,1]=True;draft[50:55,2]=True
    refined=draft.copy()
    refined[10:20,0]=True;refined[40:50,1]=False;refined[30:50,2]=True
    return edges,draft,refined


def make_demo(output):
    root=Path(output)
    if root.exists() and any(root.iterdir()):raise FileExistsError('Use a new or empty demo directory')
    root.mkdir(parents=True,exist_ok=True)
    edges,draft,refined=synthetic_case()
    for name,activity in [('primary',draft),('edited',refined)]:
        write_new(root/(name+'.rttm'),rttm_text('synthetic', ['A','B','C'], edges,activity))
    payload={'synthetic':True,'duration':6,'bin_seconds':0.1,'speaker_ids':['A','B','C'],
             'draft':draft.astype(int).tolist(),'edited':refined.astype(int).tolist()}
    write_new(root/'synthetic.json',json.dumps(payload,indent=2)+'\n')
    content='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MM-DPE · synthetic demo</title>
<style>body{font:17px system-ui,sans-serif;color:#263247;background:#faf9fd;margin:0;padding:clamp(18px,5vw,64px)}main{max-width:1050px;margin:auto}h1{font-size:42px;color:#8462c9}p{line-height:1.6}button{font:inherit;padding:9px 18px;border:1px solid #8462c9;border-radius:8px;background:white;cursor:pointer}canvas{width:100%;background:white;border:1px solid #ded8e9;border-radius:14px}input{width:100%;accent-color:#8462c9}.note{color:#596579;font-size:14px}label{display:block;margin:16px 0}.legend{display:flex;flex-wrap:wrap;gap:20px;margin:20px 0}.keep{color:#a668bd}.add{color:#20a179}.remove{color:#e33b44}video{width:100%;max-height:380px}code{background:#eee8f7;padding:2px 5px}</style>
<main><p class="note">MM-DPE / INFERENCE CODE PREVIEW</p><h1>Preserve. Recover. Correct.</h1><p>A synthetic illustration of Keep, Add and Remove. No dataset footage or trained predictions are embedded.</p><div class="legend"><strong class="keep">□ Keep</strong><strong class="add">+ Add</strong><strong class="remove">− Remove</strong></div><canvas id="timeline" width="1100" height="480" aria-label="Primary and edited speaker activity timelines"></canvas><label>Time <output id="time">0.0</output> s<input id="seek" type="range" min="0" max="6" step="0.01" value="0"></label><button id="play">Play</button> <button id="restart">Restart</button><p class="note">Identity correction is a joint Remove + Add. Keep means unchanged activity; it is not a correction gain.</p><details><summary>Load a local video for side-by-side inspection</summary><p class="note">The video stays in this browser. It does not run MM-DPE or change the synthetic timeline. Real predictions require the CLI and matching feature package.</p><input id="video-file" type="file" accept="video/*"><video id="local-video" controls hidden></video></details></main>
<script>
const data=PAYLOAD, c=document.getElementById('timeline'),ctx=c.getContext('2d'),seek=document.getElementById('seek'), play=document.getElementById('play');let running=false,t=0,last=null,objectURL=null;const colors=['#4084d7','#efb544','#27b29d'];
function draw(){ctx.clearRect(0,0,1100,480);ctx.font='600 23px system-ui';ctx.fillStyle='#263247';ctx.fillText('Initial diarization',32,38);ctx.fillText('Refined diarization',32,268);for(let group=0;group<2;group++){const rows=group?data.edited:data.draft;for(let k=0;k<3;k++){const y=65+group*230+k*47;ctx.fillStyle='#263247';ctx.font='18px system-ui';ctx.fillText(data.speaker_ids[k],35,y+19);ctx.fillStyle='#f1f4f8';ctx.fillRect(80,y,970,26);for(let i=0;i<60;i++){const x=80+i*970/60;if(rows[i][k]){ctx.fillStyle=colors[k];ctx.fillRect(x,y,970/60+0.3,26);}if(group&&data.draft[i][k]!==data.edited[i][k]){ctx.strokeStyle=data.edited[i][k]?'#1c9c75':'#e33b44';ctx.lineWidth=3;ctx.setLineDash(data.edited[i][k]?[5,3]:[]);ctx.strokeRect(x,y,970/60,26);ctx.setLineDash([]);}}}ctx.strokeStyle='#8462c9';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(80+t/6*970,55+group*230);ctx.lineTo(80+t/6*970,196+group*230);ctx.stroke();for(let s=0;s<=6;s++){ctx.fillStyle='#697386';ctx.font='14px system-ui';ctx.fillText(s+'s',76+s/6*970,219+group*230);}}document.getElementById('time').value=t.toFixed(2);seek.value=t;}
function tick(stamp){if(running){if(last!==null)t=(t+(stamp-last)/1000)%6;last=stamp;draw();requestAnimationFrame(tick);}}
play.onclick=()=>{running=!running;play.textContent=running?'Pause':'Play';last=null;if(running)requestAnimationFrame(tick)};seek.oninput=()=>{t=Number(seek.value);draw()};document.getElementById('restart').onclick=()=>{t=0;last=null;draw()};document.getElementById('video-file').onchange=e=>{const file=e.target.files[0];if(!file)return;if(objectURL)URL.revokeObjectURL(objectURL);objectURL=URL.createObjectURL(file);const v=document.getElementById('local-video');v.src=objectURL;v.hidden=false};draw();
</script></html>'''.replace('PAYLOAD',json.dumps(payload,separators=(',',':')))
    write_new(root/'index.html',content)
    return {'demo':str((root/'index.html').resolve()),'synthetic':True,'model_inference':False,'network_requests':False}

