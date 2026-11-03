"""Render original vectors and a synthetic timeline GIF. No dataset pixels."""
from pathlib import Path
import html
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from mm_dpe.demo import synthetic_case

PURPLE='#8462c9';BLUE='#4084d7';GREEN='#20a179';GOLD='#efb544';INK='#263247';RED='#e33b44'


def svg_header(w,h,title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="{PURPLE}"/></marker></defs><rect width="100%" height="100%" rx="22" fill="#fff"/><g font-family="Arial,Helvetica,sans-serif" fill="{INK}">'''


def label(x,y,text,size=19,fill=INK,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(text)}</text>'


def box(x,y,w,h,title,lines=(),fill='#f7f3fc',stroke='#d7c9ee'):
    out=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="13" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
    out+=label(x+w/2,y+31,title,22,PURPLE,700,'middle')
    for i,line in enumerate(lines):out+=label(x+w/2,y+61+i*25,line,17,INK,400,'middle')
    return out


def arrow(x1,y1,x2,y2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{PURPLE}" stroke-width="3" marker-end="url(#arrow)"/>'


def vectors(out):
    s=svg_header(1440,680,'MM-DPE: multimodal observations, prompts, unified editing, joint decoding')
    s+=label(44,51,'MM-DPE',33,PURPLE,700)+label(230,51,'Multimodal dynamic prompt editing',23)
    s+=label(44,91,'01  OBSERVE & INITIALIZE',14,'#697386',700)+label(460,91,'02  READ & CONDITION',14,'#697386',700)+label(913,91,'03  EDIT & DECODE',14,'#697386',700)
    s+=box(44,115,340,105,'Frozen audio + visual features',['Audio · Face · continuous Lip','Validity masks preserve missing evidence'],fill='#eef4fb',stroke='#bad2e8')
    s+=box(44,261,340,127,'MM Primary',['SpeakingFace · MMRelation','SC / registration · Activity','Anonymous candidate activity'],fill='#f2f7ee',stroke='#c9ddbd')
    s+=arrow(214,220,214,253)
    s+=box(461,115,345,105,'Dynamic semantic prompt',['Speaker activity and composition','Continuous Primary confidence'])
    s+=box(461,261,345,127,'Speaker-aligned evidence',['Local observations + context','Registered identity prototypes','Query-disjoint references'])
    s+=arrow(384,315,452,315)+arrow(384,168,452,168)
    s+=box(911,115,485,273,'Unified ConfidenceEditor',[],fill='#f7f3fc')
    s+=box(937,171,432,77,'Temporal attention',['Same candidate across neighboring windows'],fill='#e8f1fa',stroke='#bdd6ea')
    s+=box(937,267,432,77,'Inter-speaker attention',['Different candidates at the same time'],fill='#eaf5e5',stroke='#c9ddbd')
    s+=label(1152,373,'Two shared attention stages · 1.22M parameters',15,'#657085',400,'middle')
    s+=arrow(806,166,901,166)+arrow(806,315,901,315)
    s+=box(44,454,762,157,'Initial diarization → refined activity',[],fill='#fafbfc',stroke='#dce3ea')
    for j,col in enumerate([BLUE,GOLD,'#27b29d']):
        y=513+j*27;s+=label(66,y+15,'ABC'[j],16,col,700)
        s+=f'<rect x="94" y="{y}" width="280" height="13" rx="3" fill="#edf1f5"/><rect x="469" y="{y}" width="280" height="13" rx="3" fill="#edf1f5"/>'
        pre=[(0,60),(60,210),(210,240)][j];post=[(0,120),(60,180),(180,240)][j]
        s+=f'<rect x="{94+pre[0]}" y="{y}" width="{pre[1]-pre[0]}" height="13" rx="3" fill="{col}"/><rect x="{469+post[0]}" y="{y}" width="{post[1]-post[0]}" height="13" rx="3" fill="{col}"/>'
    s+=arrow(397,550,443,550)
    for x,title,col in [(911,'Keep','#a668bd'),(1080,'Add',GREEN),(1249,'Remove',RED)]:
        s+=f'<rect x="{x}" y="428" width="147" height="49" rx="9" fill="#fff" stroke="{col}" stroke-width="2.5"/>'+label(x+73.5,460,title,23,col,700,'middle')
    s+=arrow(1153,388,1153,419)+arrow(1153,478,1153,501)
    s+=box(911,510,485,101,'Joint minimum-risk decoding',['Pool physical views · choose an active set','Preserve exact time boundaries'],fill='#f0f4f8',stroke='#c9d7e5')
    s+=label(44,650,'Architecture overview · Figure 2 palette · original schematic, no dataset imagery',15,'#748095')+'</g></svg>'
    (out/'overview.svg').write_text(s,encoding='utf-8')
    s=svg_header(1200,420,'Local data preparation pipeline')
    s+=label(35,49,'From local recordings to an auditable prediction',28,PURPLE,700)
    steps=[('1  Local data',['Obtain authorized media','Freeze split manifests']),('2  Geometry',['Synchronize timelines','Choose visual condition']),('3  Features',['Frozen audio / Face / Lip','Masks + window bounds']),('4  Evidence',['Predicted candidates','Primary + registration']),('5  Inference',['Validate feature package','Editor → joint RTTM'])]
    for i,(title,lines) in enumerate(steps):
        x=35+i*235;s+=box(x,100,210,132,title,lines,fill='#f7f3fc' if i<4 else '#eaf5e5')
        if i<4:s+=arrow(x+211,164,x+229,164)
    s+=label(35,288,'EXTERNAL PREPARATION',14,'#748095',700)+label(975,288,'INCLUDED CLI',14,GREEN,700)
    s+=label(35,337,'Keep reference speech and identity labels in a separate scoring process.',20)
    s+=label(35,376,'Dataset files, checkpoints and feature caches stay outside the repository.',18,'#748095')+'</g></svg>'
    (out/'data-pipeline.svg').write_text(s,encoding='utf-8')


def animation(out):
    from PIL import Image,ImageDraw,ImageFont
    _,draft,edited=synthetic_case()
    def font(size,bold=False):
        choices=['arialbd.ttf' if bold else 'arial.ttf','DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf']
        for name in choices:
            try:return ImageFont.truetype(name,size)
            except OSError:pass
        return ImageFont.load_default()
    frames=[]
    for frame in range(60):
        t=frame/10
        im=Image.new('RGB',(1160,500),'#faf9fd');d=ImageDraw.Draw(im)
        d.text((32,24),'MM-DPE',font=font(29,True),fill=PURPLE)
        d.text((205,30),'Preserve. Recover. Correct.',font=font(23),fill=INK)
        d.text((32,67),'Synthetic illustration | No dataset footage or model prediction',font=font(16),fill='#697386')
        for group,activity in enumerate([draft,edited]):
            base=103+group*187
            d.rounded_rectangle((24,base,1135,base+172),radius=12,fill='white',outline='#ded8e9',width=1)
            d.text((42,base+12),'Initial diarization' if group==0 else 'Refined diarization',font=font(21,True),fill=INK)
            for k,col in enumerate([BLUE,GOLD,'#27b29d']):
                y=base+51+k*32;d.text((46,y-1),'ABC'[k],font=font(18,True),fill=col)
                d.rectangle((88,y,1108,y+19),fill='#f0f3f7')
                for i in range(60):
                    x=88+i*17
                    if activity[i,k]:d.rectangle((x,y,x+16,y+19),fill=col)
                    if group and draft[i,k]!=edited[i,k]:
                        d.rectangle((x,y,x+16,y+19),outline=GREEN if edited[i,k] else RED,width=2)
            x=88+t*170;d.line((x,base+42,x,base+143),fill=PURPLE,width=3)
            for sec in range(7):d.text((83+sec*170,base+146),f'{sec}s',font=font(12),fill='#748095')
        d.text((32,477),'Keep: unchanged',font=font(15,True),fill='#a668bd')
        d.text((250,477),'Add: activate',font=font(15,True),fill=GREEN)
        d.text((450,477),'Remove: deactivate',font=font(15,True),fill=RED)
        d.text((968,477),f'Time {t:.1f} s',font=font(15),fill=INK)
        frames.append(im)
    frames[0].save(out/'actions.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True)
    frames[32].save(out/'actions.png')


if __name__=='__main__':
    out=ROOT/'assets';out.mkdir(exist_ok=True)
    vectors(out);animation(out)
    print('Rendered original overview, data pipeline, synthetic GIF and poster.')

