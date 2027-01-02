"""Build dist/portfolio.html from project-local, reviewed assets. No network."""
import base64
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
BUILD = ROOT / 'build'
DIST = ROOT / 'dist'

def sha(data): return hashlib.sha256(data).hexdigest()

def local_resource(relative):
    path=(ROOT/relative).resolve()
    if not path.is_relative_to((ROOT/'assets').resolve()):
        raise ValueError(f'Resource outside assets/: {relative}')
    if not path.is_file(): raise FileNotFoundError(path)
    return path

def data_uri(entry):
    data=local_resource(entry['path']).read_bytes()
    if sha(data)!=entry['sha256']:
        raise ValueError(f"Resource changed since review: {entry['path']}; review it and update assets/resources.json explicitly")
    if entry['mime'] not in {'image/webp','image/png','image/jpeg','font/ttf'}:
        raise ValueError('Unexpected resource MIME')
    return f"data:{entry['mime']};base64,"+base64.b64encode(data).decode('ascii')

class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.slides=[]; self.ids=[]; self.images=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('srcset'): raise ValueError('srcset is not used by the reviewed standalone presentation')
        if tag in {'iframe','object','embed'}: raise ValueError('External/embedded documents are not allowed')
        if tag in {'source','audio','video'} and a.get('src') and not a['src'].startswith('data:'):
            raise ValueError('Non-embedded media')
        if a.get('poster') and not a['poster'].startswith('data:'): raise ValueError('Non-embedded poster')
        if a.get('id'): self.ids.append(a['id'])
        if tag=='section' and 'slide' in a.get('class','').split(): self.slides.append(a.get('id'))
        if tag=='img' and a.get('src'):
            if not a['src'].startswith('data:image/'): raise ValueError('Non-embedded image')
            self.images+=1
        if tag=='script' and a.get('src'): raise ValueError('External script is not allowed')
        if tag=='link' and a.get('href') and not a['href'].startswith(('data:','#')):
            raise ValueError('Non-embedded linked resource is not allowed')

def build():
    manifest=json.loads((ROOT/'assets/resources.json').read_text(encoding='utf-8'))
    html=(SRC/'portfolio-5k.template.html').read_text(encoding='utf-8')
    slides=(SRC/'portfolio-5k-slides.html').read_text(encoding='utf-8')
    assert html.count('<main>')==1 and html.count('</main>')==1
    html=re.sub(r'<main>.*?</main>',lambda _:slides,html,count=1,flags=re.S)
    html=html.replace('</head>','<style>\n'+(SRC/'portfolio-5k-overrides.css').read_text(encoding='utf-8')+'\n</style></head>')
    html=html.replace('01 / 09','01 / 13')
    hint='Полный фрагмент открывается по нажатию.'
    html=html.replace(hint,'<span class="screen-only">'+hint+'</span>')
    html=re.sub(r'@media\s*\(max-width:', '@media screen and (max-width:', html)
    used=[]
    for key,entry in manifest['images'].items():
        token='{{image:'+key+'}}'
        if token in html:
            html=html.replace(token,data_uri(entry)); used.append(key)
    assert set(used)==set(manifest['images']), 'Unexpected unused/missing approved image'
    html=html.replace('{{font}}',data_uri(manifest['font']))
    html=html.replace('{{font-license}}',local_resource(manifest['font']['license_path']).read_text(encoding='utf-8'))
    assert not re.search(r'\{\{[^}]+\}\}',html), 'Unresolved template token'
    assert not re.search(r'@import\b',html,re.I), 'CSS imports are not allowed'
    for url in re.findall(r'url\([\s\'\"]*([^\)\'\"]+)',html):
        assert url.startswith(('data:','#')), 'External CSS resource: '+url[:100]
    check=Check(); check.feed(html)
    assert len(check.slides)==13, f'Expected 13 slides, got {check.slides}'
    assert len(check.ids)==len(set(check.ids)), 'Duplicate IDs'
    assert check.images==len(used), 'Unexpected image count'
    visible=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',html))
    for phrase in ['Архитектор ИИ-систем','Институциональная память','конкурентное преимущество','Превращаю компетенции специалистов','цифровые активы компании','платформа автоматизации разработки','демо-платформа и агентный контур','кабинет администратора и кабинет поддержки','реализовано в контуре','входящих медиа','143 узла и 181 соединение','ADDIE','Выводы и гипотезы','SelfCoder','Langfuse','Figma','Заявляю только те цифры','По моим данным на 30.10.2026','Версия портфолио: ноябрь 2026','MVP/демо','синтетическими засеянными данными','не готовый E2E production']:
        assert phrase.casefold() in visible.casefold(), f'Missing required thesis: {phrase}'
    BUILD.mkdir(exist_ok=True); DIST.mkdir(exist_ok=True)
    target=DIST/'portfolio.html'; candidate=BUILD/'portfolio.html.tmp'
    candidate.write_text(html,encoding='utf-8'); candidate.replace(target)
    receipt={'html':'dist/portfolio.html','sha256':sha(target.read_bytes()),'slides':check.slides,'images':used,
             'sources':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in [SRC/'portfolio-5k.template.html',SRC/'portfolio-5k-slides.html',SRC/'portfolio-5k-overrides.css',ROOT/'assets/resources.json']}}
    (BUILD/'html-build.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('BUILT',target, target.stat().st_size,'bytes')
    print('SLIDES',len(check.slides),'EMBEDDED IMAGES',check.images)
    print('SHA256',receipt['sha256'])
    print('PDF is current only after export_portfolio_pdf.py and verify_portfolio_pdf.py succeed.')

if __name__=='__main__': build()
