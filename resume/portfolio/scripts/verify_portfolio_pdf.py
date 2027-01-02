"""Check the newly exported PDF and its relationship to the current HTML."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'dist/Николай_Карпов_AI_портфолио.pdf'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(pdf=DEFAULT,require_receipt=None):
    pdf=Path(pdf).resolve()
    info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
    assert re.search(r'Pages:\s+13\b',info), info
    text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True)
    pages=text.split('\f')
    if not pages[-1].strip(): pages.pop()
    assert len(pages)==13, len(pages)
    normalized=re.sub(r'\s+',' ',text).casefold()
    compact=re.sub(r'\s+','',normalized)
    required=['Архитектор ИИ-систем','Институциональная память','конкурентное преимущество','Превращаю компетенции специалистов','цифровые активы компании','платформа автоматизации разработки','демо-платформа и агентный контур','кабинет администратора и кабинет поддержки','реализовано в контуре','входящих медиа','143 узла и 181 соединение','готовой платформы n8n','ADDIE','Выводы и гипотезы','SelfCoder','Figma','тестирование','Langfuse','LiteLLM','ПИР-Система','kilo-canon','canon-owner','Заявляю только те цифры','По моим данным на 30.10.2026','Версия портфолио: ноябрь 2026','MVP/демо','синтетическими засеянными данными','не готовый E2E production']
    for phrase in required:
        assert phrase.casefold() in normalized or re.sub(r'\s+','',phrase.casefold()) in compact, f'Missing required phrase: {phrase}'
    for n,p in enumerate(pages,1):
        lines=[line.strip() for line in p.splitlines() if line.strip()]
        assert len(''.join(lines))>200, f'Empty or orphan page {n}: {lines}'
        print(f'PAGE {n:02}: {len(lines)} lines, {len(p)} characters; {lines[0][:110]}')
    for forbidden in ['softlab','генбанк','git.dos.','@mailigors','/Users/nik/']:
        assert forbidden.casefold() not in normalized and re.sub(r'\s+','',forbidden.casefold()) not in compact, f'Unexpected private identifier: {forbidden}'
    if require_receipt is None: require_receipt=pdf==DEFAULT.resolve()
    if require_receipt:
        receipt=json.loads((ROOT/'build/pdf-export.json').read_text(encoding='utf-8'))
        assert receipt['pdf_sha256']==digest(pdf), 'PDF differs from verified export'
        assert receipt['html_sha256']==digest(ROOT/'dist/portfolio.html'), 'PDF is stale: HTML changed after export'
        assert receipt['media']=='print' and receipt['fonts_ready'] and receipt['images_decoded'], 'Incomplete export protocol'
        assert receipt['blocked_external_requests']==[], 'Export attempted a non-local dependency'
    print('PASS: 13 substantive pages, required topics, private identifier check'+(', fresh export receipt.' if require_receipt else '.'))
    print('BYTES',pdf.stat().st_size)
    print('SHA256',digest(pdf))
    return {'pages':13,'bytes':pdf.stat().st_size,'sha256':digest(pdf)}

if __name__=='__main__': verify(Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT)
