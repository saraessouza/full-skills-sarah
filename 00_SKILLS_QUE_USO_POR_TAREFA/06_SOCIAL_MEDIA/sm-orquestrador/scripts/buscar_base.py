"""Busca local com acentos normalizados. Sem rede, dependencia ou envio de dados."""
from pathlib import Path
import argparse, collections, json, math, re, unicodedata, sys

def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))

def tokens(s): return re.findall(r'[a-z0-9]{2,}',normalizar(s))

def buscar(corpus,consulta,fonte='',limite=6,janela=1500,incluir_apoio=False):
    terms=tokens(consulta); wanted=set(terms); docs=[]
    source_map={r['id']:r for r in json.loads((corpus/'fontes.json').read_text(encoding='utf-8'))}
    for line in (corpus/'trechos.jsonl').read_text(encoding='utf-8').split('\n'):
        if not line.strip(): continue
        row=json.loads(line)
        if fonte and normalizar(fonte) not in normalizar(row['arquivo']+' '+row['fonte']): continue
        role=source_map[row['fonte']].get('papel','a_classificar')
        if not fonte and not incluir_apoio and role not in ['base_teorica','resumo_de_aula_ou_links_auxiliares','nota_sem_fontes_empiricas_verificadas']:continue
        # EPUBs e DOCX podem ter unidades grandes: janelas sobrepostas preservam localizador.
        txt=row['texto']
        for start in range(0,len(txt),2400):
            part=txt[start:start+3000]; counts=collections.Counter(tokens(part))
            hit=wanted & counts.keys()
            if not hit: continue
            score=sum(1+math.log1p(counts[t]) for t in hit)+3*len(hit)/max(1,len(wanted))
            if normalizar(consulta) in normalizar(part): score+=8
            docs.append((score,row,start,part))
    out=[]; seen=set()
    for score,row,start,part in sorted(docs,key=lambda x:x[0],reverse=True):
        key=(row['fonte'],row['localizador'],start)
        if key in seen: continue
        seen.add(key)
        position=min((normalizar(part).find(t) for t in wanted if t in normalizar(part)),default=0)
        excerpt=part[max(0,position-250):max(0,position-250)+janela]
        out.append(dict(fonte=row['fonte'],arquivo=row['arquivo'],localizador=row['localizador'],
                        deslocamento=start,trecho=excerpt,papel=source_map[row['fonte']]['papel'],origem_texto=row.get('origem_texto','extracao_nativa'),pontuacao=round(score,2)))
        if len(out)>=limite: break
    return out

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('consulta');p.add_argument('--fonte',default='')
    p.add_argument('--limite',type=int,default=6);p.add_argument('--janela',type=int,default=1500)
    p.add_argument('--corpus',type=Path,default=Path(__file__).resolve().parents[1]/'references'/'corpus')
    p.add_argument('--incluir-apoio',action='store_true')
    a=p.parse_args();print(json.dumps(buscar(a.corpus,a.consulta,a.fonte,a.limite,a.janela,a.incluir_apoio),ensure_ascii=False,indent=2))

if __name__=='__main__':main()
