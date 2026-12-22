"""Confere rastreabilidade declarada. Nao comprova verdade ou qualidade semantica."""
from pathlib import Path
from functools import lru_cache
import argparse,datetime as dt,json,sys

@lru_cache(maxsize=4)
def indice_fontes(corpus):
    result={}
    with (Path(corpus)/'trechos.jsonl').open(encoding='utf-8') as f:
        for line in f:
            if line.strip():
                r=json.loads(line);result.setdefault(r['fonte'],set()).add(r['localizador'])
    return result

def texto_copy(d,campo):
    def textos(x):
        if isinstance(x,str):return [x]
        if isinstance(x,list):return [s for item in x for s in textos(item)]
        if isinstance(x,dict):return [s for item in x.values() for s in textos(item)]
        return []
    return '\n'.join(textos(d.get('copy',{}).get(campo)))

def erros_fundamentacao(d,corpus=None,agora=None):
    errors=[];now=agora or dt.datetime.now(dt.timezone.utc)
    corpus=corpus or Path(__file__).resolve().parents[1]/'references'/'corpus'
    if d.get('schema_version')!=2:errors.append('Registro exige schema_version 2 e revisao de conhecimento/fundamentacao.')
    knowledge=d.get('conhecimento_cliente',{})
    if knowledge.get('cliente_id')!=d.get('cliente_id'):errors.append('Base de conhecimento pertence a outro cliente ou nao foi identificada.')
    sources={x.get('id'):x for x in knowledge.get('fontes',[]) if isinstance(x,dict) and x.get('id')}
    facts={x.get('id'):x for x in knowledge.get('fatos',[]) if isinstance(x,dict) and x.get('id')}
    claims=d.get('alegacoes',[])
    if knowledge.get('alegacoes_revisadas') is not True:errors.append('Copy ainda sem revisao de cobertura das alegacoes.')
    if not claims and not knowledge.get('justificativa_sem_alegacoes'):errors.append('Lista vazia de alegacoes sem justificativa editorial.')
    for claim in claims:
        field=claim.get('campo');quote=claim.get('trecho') or claim.get('texto')
        text=texto_copy(d,field)
        if not isinstance(quote,str) or not quote.strip() or quote not in text:
            errors.append('Alegacao nao localizada literalmente na copy atual.')
        fact=facts.get(claim.get('fato_id'))
        if not fact:errors.append('Alegacao sem fato identificado na base do cliente.');continue
        if fact.get('estado')!='confirmado':errors.append('Alegacao depende de fato nao confirmado: '+str(fact.get('id')))
        if fact.get('cliente_id')!=d.get('cliente_id'):errors.append('Fato de outro cliente.')
        for key in ['enunciado','escopo','fonte_id']:
            if not fact.get(key):errors.append('Fato incompleto: '+key)
        source=sources.get(fact.get('fonte_id'))
        if not source:errors.append('Fonte do fato nao cadastrada.');continue
        for key in ['referencia','localizador','trecho_original','consultada_em','escopo']:
            if not source.get(key):errors.append('Evidencia do cliente incompleta: '+key)
        if source.get('tipo') not in ['documento_cliente','confirmacao_responsavel','fonte_primaria_externa']:
            errors.append('Tipo de fonte nao sustenta fato do cliente.')
        if source.get('tipo')=='confirmacao_responsavel' and not source.get('responsavel'):
            errors.append('Confirmacao tecnica sem responsavel identificado.')
        if fact.get('categoria')=='condicao_comercial' and source.get('tipo')=='fonte_primaria_externa':
            errors.append('Fonte externa nao confirma condicao comercial propria do cliente.')
        for record in [fact,source]:
            if record.get('valido_ate'):
                try:
                    expiry=dt.datetime.fromisoformat(record['valido_ate'])
                    if expiry.tzinfo is None or expiry<=now:errors.append('Evidencia vencida ou sem fuso.')
                    elif d.get('agendamento',{}).get('scheduled_at'):
                        scheduled=dt.datetime.fromisoformat(d['agendamento']['scheduled_at'])
                        if scheduled.tzinfo and scheduled>expiry:errors.append('Evidencia vence antes do agendamento pretendido.')
                except ValueError:errors.append('Validade de evidencia invalida.')
    fund=d.get('fundamentacao',{})
    techniques=fund.get('tecnicas',[])
    if not techniques:errors.append('Sem demonstracao de tecnica aplicada na peca.')
    idx=indice_fontes(str(corpus))
    for tech in techniques:
        for key in ['fonte_id','localizador','principio','decisao','campo','trecho','funcao','adequacao_marca']:
            if not tech.get(key):errors.append('Aplicacao teorica incompleta: '+key)
        if tech.get('localizador') not in idx.get(tech.get('fonte_id'),set()):errors.append('Fonte ou localizador teorico inexistente no corpus.')
        text=texto_copy(d,tech.get('campo'))
        if not isinstance(tech.get('trecho'),str) or not tech['trecho'].strip() or tech['trecho'] not in text:
            errors.append('Tecnica sem passagem literal na copy atual.')
    bridge=fund.get('intersecao',{})
    for key in ['interesse_publico','mensagem_marca','ponte']:
        if not bridge.get(key):errors.append('Intersecao criativa incompleta: '+key)
    review=fund.get('revisao',{})
    if review.get('estado')!='revisada':errors.append('Aplicacao teorica ainda sem revisao editorial.')
    for key in ['tipo','efeito_identificado','ponte_identificada','limites','hash_copy']:
        if not review.get(key):errors.append('Revisao da aplicacao teorica incompleta: '+key)
    return errors

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();p.add_argument('arquivo',type=Path);a=p.parse_args()
    d=json.loads(a.arquivo.read_text(encoding='utf-8-sig'));errors=erros_fundamentacao(d)
    from controle_editorial import snapshot
    if d.get('fundamentacao',{}).get('revisao',{}).get('hash_copy')!=snapshot(d,'copy',a.arquivo.resolve().parent):
        errors.append('Revisao de fundamentacao pertence a outra versao da copy/evidencias.')
    print(json.dumps({'ok':not errors,'erros':errors,'limite':'Rastreabilidade declarada; nao prova verdade factual nem qualidade semantica.'},ensure_ascii=False,indent=2))
    sys.exit(2 if errors else 0)

if __name__=='__main__':main()
