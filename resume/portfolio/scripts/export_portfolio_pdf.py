"""Export local HTML with the already installed Playwright/Chromium. No installs."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote, urlparse
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from verify_portfolio_pdf import verify

ROOT=Path(__file__).resolve().parents[1]
HTML=ROOT/'dist/portfolio.html'
PDF=ROOT/'dist/Николай_Карпов_AI_портфолио.pdf'
BUILD=ROOT/'build'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def check_layout(page):
    report=page.evaluate('''() => ({
      width: innerWidth, overflow: document.documentElement.scrollWidth>innerWidth,
      slides:[...document.querySelectorAll('.slide')].map(s=>{
        const f=s.querySelector('.slide-foot').getBoundingClientRect();
        return {id:s.id,overflow:s.scrollHeight>s.clientHeight+2,
          overlap:[...s.children].filter(e=>!e.classList.contains('slide-foot')&&e.getBoundingClientRect().bottom>f.top-4).map(e=>e.tagName)};
      }),
      images:[...document.querySelectorAll('main img')].map(i=>({loaded:i.complete&&i.naturalWidth>0,width:i.naturalWidth,height:i.naturalHeight})),
      contain:[...document.querySelectorAll('.image-btn img')].every(i=>getComputedStyle(i).objectFit==='contain'),
      unresolved: /\\{\\{image:/.test(document.documentElement.outerHTML)
    })''')
    assert not report['overflow'] and len(report['slides'])==13, report
    assert all(not s['overflow'] and not s['overlap'] for s in report['slides']), report
    assert report['contain'] and not report['unresolved'] and all(i['loaded'] for i in report['images']), report
    return report

def decode_images(page):
    return page.evaluate('''async () => {
      const out = [];
      for (const [idx,i] of [...document.querySelectorAll('main img')].entries()) {
        let ok = true, err = '';
        try { await i.decode(); } catch (e) { ok = false; err = String(e); }
        out.push({idx, ok, err, w:i.naturalWidth, h:i.naturalHeight, display:getComputedStyle(i).display});
      }
      return out;
    }''')

def export(previews=False):
    if not HTML.is_file(): raise SystemExit('Run build_portfolio_5k.py first')
    BUILD.mkdir(exist_ok=True)
    target=BUILD/'portfolio-export.pdf'
    html_hash=digest(HTML)
    preview_dir=BUILD/'previews'; preview_dir.mkdir(exist_ok=True)
    blocked=[]
    with sync_playwright() as p:
        executable=Path(p.chromium.executable_path)
        if executable.is_file():
            browser=p.chromium.launch(headless=True)
        else:
            # macOS 13 has no bundled build for newer Playwright; use system Chrome.
            try:
                browser=p.chromium.launch(headless=True, channel="chrome")
            except Exception as exc:
                raise SystemExit(f'Installed Chromium binary is missing and Chrome launch failed: {exc}')
        try:
            context=browser.new_context(viewport={'width':5120,'height':2880})
            def route_request(route):
                url=route.request.url
                allowed=url.startswith(('data:','blob:'))
                if url.startswith('file:'):
                    parsed=urlparse(url)
                    allowed=parsed.netloc in {'','localhost'} and Path(unquote(parsed.path)).resolve()==HTML.resolve()
                if allowed: route.continue_()
                else: blocked.append(url); route.abort()
            context.route('**/*',route_request)
            page=context.new_page()
            page.goto(HTML.as_uri(),wait_until='load')
            page.wait_for_function("() => Array.from(document.querySelectorAll('main img')).every(i => i.complete && i.naturalWidth > 0)")
            page.emulate_media(media='screen',reduced_motion='reduce')
            page.evaluate('() => document.fonts.ready')
            img_status=decode_images(page)
            failed=[x for x in img_status if not x['ok']]
            assert not failed, f'Undecodable images: {failed}'
            screen=check_layout(page)
            if previews:
                for selector in ['profile','memory','learning','economics','audit']:
                    page.locator('#'+selector).screenshot(path=str(preview_dir/f'html-{selector}.png'),scale='css')
            page.set_viewport_size({'width':1920,'height':1080})
            page.emulate_media(media='print',reduced_motion='reduce')
            page.evaluate('() => document.fonts.ready')
            img_status=decode_images(page)
            failed=[x for x in img_status if not x['ok']]
            assert not failed, f'Undecodable images: {failed}'
            printed=check_layout(page)
            fonts_ready=page.evaluate("() => document.fonts.status==='loaded' && [...document.fonts].every(f=>f.status!=='error')")
            images_decoded=all(i['loaded'] for i in printed['images'])
            assert fonts_ready and images_decoded, 'Resource readiness check failed'
            assert not blocked, f'Non-local dependencies: {blocked}'
            page.pdf(path=str(target),width='1920px',height='1080px',margin={'top':'0','bottom':'0','left':'0','right':'0'},prefer_css_page_size=True,print_background=True,display_header_footer=False,tagged=True,outline=True)
            assert not blocked, f'Non-local dependency requested during PDF export: {blocked}'
            version=browser.version
        finally: browser.close()
    assert not blocked, f'Non-local dependency requested: {blocked}'
    assert digest(HTML)==html_hash, 'HTML changed during export; old dist PDF preserved'
    result=verify(target,require_receipt=False)
    if previews:
        for n in [1,4,5,7,10]:
            subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-scale-to','1600','-png','-singlefile',str(target),str(preview_dir/f'pdf-{n:02}')],check=True)
    receipt={'created_at':datetime.now(timezone.utc).isoformat(),'html':'dist/portfolio.html','html_sha256':html_hash,
             'pdf':'dist/Николай_Карпов_AI_портфолио.pdf','pdf_sha256':result['sha256'],
             'media':'print','fonts_ready':fonts_ready,'images_decoded':images_decoded,'blocked_external_requests':blocked,
             'playwright':importlib.metadata.version('playwright'),'chromium':version,
             'screen':screen,'print':printed,'pages':result['pages']}
    receipt_path=BUILD/'pdf-export.json'
    old_receipt=receipt_path.read_bytes() if receipt_path.exists() else None
    pending=BUILD/'pdf-export.next.json'
    pending.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pending.replace(receipt_path)
    try:
        target.replace(PDF)  # old PDF is retained until all generation/checks/receipt writes succeed
    except Exception:
        if old_receipt is None: receipt_path.unlink(missing_ok=True)
        else:
            pending.write_bytes(old_receipt); pending.replace(receipt_path)
        raise
    verify(PDF)
    print('EXPORTED FRESH PDF',PDF)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--previews',action='store_true',help='Also save 5K HTML and rendered PDF previews in build/previews/')
    args=parser.parse_args(); export(args.previews)
