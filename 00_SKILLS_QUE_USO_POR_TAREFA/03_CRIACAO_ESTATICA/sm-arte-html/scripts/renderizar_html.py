"""Exporta UMA prancheta HTML local para PNG. Nao interage com navegador do usuario."""
from pathlib import Path
import argparse,json,sys
from playwright.sync_api import sync_playwright

def conferir(page,width,height):
    page.evaluate('document.fonts.ready')
    page.locator('[data-artboard]').wait_for()
    if page.locator('[data-artboard]').count()!=1:raise ValueError('Usar exatamente uma prancheta por arquivo.')
    page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
    report=page.evaluate('''() => {
      const b=document.querySelector('[data-artboard]').getBoundingClientRect();
      return {width:b.width,height:b.height,
        imagensAusentes:Array.from(document.images).filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src')),
        overflow:Array.from(document.querySelectorAll('[data-check-overflow]')).filter(e=>{
          const s=getComputedStyle(e);const r=document.createRange();r.selectNodeContents(e);
          const outside=Array.from(r.getClientRects()).some(t=>t.left<b.left-1||t.right>b.right+1||t.top<b.top-1||t.bottom>b.bottom+1);
          const clippedX=['hidden','clip','auto','scroll'].includes(s.overflowX)&&e.scrollWidth>e.clientWidth+1;
          const clippedY=['hidden','clip','auto','scroll'].includes(s.overflowY)&&e.scrollHeight>e.clientHeight+1;
          return outside||clippedX||clippedY;
        }).map(e=>e.textContent.slice(0,100))};
    }''')
    if round(report['width'])!=width or round(report['height'])!=height:raise ValueError('Dimensoes da prancheta diferem da exportacao: '+str(report))
    if report['imagensAusentes'] or report['overflow']:raise ValueError('Falha na conferência: '+str(report))
    return report

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    a=argparse.ArgumentParser();a.add_argument('html',type=Path);a.add_argument('--saida',type=Path,required=True)
    a.add_argument('--largura',type=int,required=True);a.add_argument('--altura',type=int,required=True);a.add_argument('--browser',default='chrome')
    args=a.parse_args()
    if not args.html.is_file():a.error('HTML nao encontrado.')
    if args.largura<=0 or args.altura<=0:a.error('Dimensoes devem ser positivas.')
    args.saida.parent.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel=args.browser,headless=True)
        page=browser.new_page(viewport={'width':args.largura,'height':args.altura},device_scale_factor=1)
        page.goto(args.html.resolve().as_uri(),wait_until='networkidle')
        report=conferir(page,args.largura,args.altura)
        page.locator('[data-artboard]').screenshot(path=str(args.saida),animations='disabled')
        browser.close()
    print(json.dumps({'png':str(args.saida.resolve()),'conferencia':report,'inspecao_visual':'pendente'},ensure_ascii=False))

if __name__=='__main__':main()
