"""Render frozen local excerpts; --refresh explicitly stages an external update.

Normal operation never reads external_origin. Refresh writes a review candidate,
not an approved resource. It never modifies the portfolio's text or screenshots.
"""
import argparse
import difflib
import hashlib
import json
from html import escape
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
APPROVED=ROOT/'assets/evidence/approved-text'
OUTPUT=ROOT/'build/evidence'
def sha(text): return hashlib.sha256(text.encode('utf-8')).hexdigest()

def validate(snapshot,check_hash=True):
    if snapshot.get('schema')!=1: raise ValueError('Unknown excerpt schema')
    previous=0
    for part in snapshot['sections']:
        start,end=part['start'],part['end']
        if not isinstance(start,int) or not isinstance(end,int) or start<=previous or end<start:
            raise ValueError('Invalid, overlapping, or unsorted source ranges')
        if not part['text'].strip(): raise ValueError('Empty source excerpt')
        if check_hash and sha(part['text'])!=part['sha256']: raise ValueError('Approved excerpt content changed without review')
        if any(term.casefold() in part['text'].casefold() for term in snapshot['forbidden']):
            raise ValueError(f"Disclosure restriction in {snapshot['id']}:{start}-{end}")
        previous=end

def render(snapshot):
    validate(snapshot)
    css=(ROOT/'src/evidence.css').read_text(encoding='utf-8')
    blocks=[]
    for part in snapshot['sections']:
        start,end,text=part['start'],part['end'],part['text']
        blocks.append(f'<section><div class="range">Строки {start}–{end}</div><pre>{escape(text)}</pre></section>')
    title,label,display=snapshot['title'],snapshot['label'],snapshot['display_path']
    return f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><link rel="icon" href="data:,"><style>{css}</style><body><header><div class="label">{escape(label)}</div><h1>{escape(title)}</h1><div class="file">{escape(display)}</div></header>{''.join(blocks)}<footer>Документальное свидетельство: текст выбранных фрагментов исходного файла. Не макет приложения. Пропуски между диапазонами обозначены номерами строк.</footer></body></html>'''

def ordinary():
    entries=sorted(APPROVED.glob('*.json'))
    if not entries: raise ValueError('No approved local excerpts')
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for path in entries:
        snapshot=json.loads(path.read_text(encoding='utf-8'))
        if snapshot.get('state')!='APPROVED_BASELINE': raise ValueError('Not an approved local snapshot')
        target=OUTPUT/(snapshot['id']+'.html')
        target.write_text(render(snapshot),encoding='utf-8')
        print('LOCAL',target.relative_to(ROOT))
    print('External documents were NOT read. Approved images were NOT replaced.')

def refresh(key,source,ranges=None):
    if not key or Path(key).name!=key: raise ValueError('Invalid evidence key')
    approved=json.loads((APPROVED/(key+'.json')).read_text(encoding='utf-8'))
    if approved.get('state')!='APPROVED_BASELINE': raise ValueError('Refresh requires an approved local baseline')
    validate(approved)
    # This is the only code path allowed to read the explicitly supplied document.
    raw=source.read_text(encoding='utf-8'); lines=raw.splitlines()
    candidate=json.loads(json.dumps(approved))
    if ranges:
        candidate['sections']=[{'start':s,'end':e,'text':'','sha256':''} for s,e in ranges]
    for part in candidate['sections']:
        if part['start']<1 or part['end']<part['start']: raise ValueError('Invalid source range')
        if part['end']>len(lines): raise ValueError('Source is shorter than the reviewed range; review ranges explicitly')
        part['text']='\n'.join(lines[part['start']-1:part['end']])
        part['sha256']=sha(part['text'])
    validate(candidate)
    candidate.update(state='REVIEW_REQUIRED',external_origin=str(source.resolve()),source_sha256=sha(raw),baseline_sha256=sha((APPROVED/(key+'.json')).read_text(encoding='utf-8')))
    dest=OUTPUT/'candidates'/key; dest.mkdir(parents=True,exist_ok=True)
    old='\n'.join(p['text'] for p in approved['sections'])
    new='\n'.join(p['text'] for p in candidate['sections'])
    (dest/'diff.txt').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='approved',tofile='candidate')),encoding='utf-8')
    (dest/'candidate.json').write_text(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (dest/'candidate.html').write_text(render(candidate),encoding='utf-8')
    print('REVIEW REQUIRED',dest)
    print('No approved snapshot, image or dist file was modified.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--refresh',metavar='KEY',help='Explicitly stage new external excerpts, never approve them automatically')
    p.add_argument('--source',type=Path,help='External document, required only with --refresh')
    p.add_argument('--ranges',help='Explicit candidate ranges, e.g. 1:11,15:22; never edits the approved baseline')
    a=p.parse_args()
    if bool(a.refresh)!=bool(a.source): p.error('--refresh and --source must be used together')
    if a.ranges and not a.refresh: p.error('--ranges requires --refresh and --source')
    ranges=None
    if a.ranges:
        try:
            ranges=[tuple(map(int,r.split(':'))) for r in a.ranges.split(',')]
            if any(len(r)!=2 for r in ranges): raise ValueError()
        except ValueError: p.error('--ranges must be start:end pairs separated by commas')
    if a.refresh: refresh(a.refresh,a.source.resolve(),ranges)
    else: ordinary()
