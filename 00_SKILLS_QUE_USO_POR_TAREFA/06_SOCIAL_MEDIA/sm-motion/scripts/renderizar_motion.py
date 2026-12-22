"""Renderiza motion HTML local deterministico em MP4 silencioso, sem alpha."""
from pathlib import Path
import argparse, json, math, subprocess, tempfile,sys
from playwright.sync_api import sync_playwright

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('html',type=Path);p.add_argument('--saida',type=Path,required=True)
    p.add_argument('--largura',type=int,required=True);p.add_argument('--altura',type=int,required=True)
    p.add_argument('--fps',type=int,default=24);p.add_argument('--duracao',type=float,required=True)
    a=p.parse_args()
    if not a.html.is_file():p.error('HTML nao encontrado.')
    if min(a.largura,a.altura,a.fps,a.duracao)<=0:p.error('Dimensoes, fps e duracao devem ser positivos.')
    if a.largura%2 or a.altura%2:p.error('H.264 yuv420p requer dimensoes pares.')
    a.saida.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='sm-motion-') as tmp, sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':a.largura,'height':a.altura},device_scale_factor=1)
        page.goto(a.html.resolve().as_uri(),wait_until='networkidle');page.evaluate('document.fonts.ready')
        if page.locator('[data-artboard]').count()!=1:raise ValueError('Usar exatamente uma prancheta.')
        if not page.evaluate('typeof window.renderFrame === "function"'):raise ValueError('Definir window.renderFrame(t).')
        page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
        if page.evaluate('Array.from(document.images).some(i=>!i.naturalWidth)'):raise ValueError('Imagem ausente.')
        box=page.locator('[data-artboard]').bounding_box()
        if round(box['width'])!=a.largura or round(box['height'])!=a.altura:raise ValueError('Dimensoes da prancheta incorretas.')
        count=math.ceil(a.fps*a.duracao)
        for i in range(count):
            page.evaluate('(t)=>window.renderFrame(t)',i/a.fps)
            page.locator('[data-artboard]').screenshot(path=str(Path(tmp)/f'{i:06d}.png'),animations='disabled')
        browser.close()
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(a.fps),'-i',str(Path(tmp)/'%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(a.saida.resolve())],check=True)
    print(json.dumps({'video':str(a.saida.resolve()),'frames':count,'fps':a.fps,'duracao_real':count/a.fps,'audio':False,'alpha':False,'inspecao_visual':'pendente'},ensure_ascii=False))

if __name__=='__main__':main()
