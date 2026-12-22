"""Verifica integridade editorial e aprovacoes locais; nao publica nem envia mensagens.

Registro de aprovacao e feito pelo agente SOMENTE apos resposta humana explicita.
Os hashes detectam mudancas de versao; nao sao autenticacao ou prova de autoria.
"""
from pathlib import Path
import argparse, datetime as dt, hashlib, json, sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from validar_fundamentacao import erros_fundamentacao

TIPOS=('plano','copy','criativo')

def ler(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def hash_json(obj): return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def hash_arquivo(path):
    with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def snapshot(d,tipo,base):
    if tipo=='plano': return hash_json({'plano':d.get('plano',{}),'formato':d.get('formato',{}),'hipotese':d.get('hipotese',{})})
    if tipo=='copy':
        fund=d.get('fundamentacao',{})
        return hash_json({'copy':d.get('copy',{}),'plano_hash':snapshot(d,'plano',base),
                         'conhecimento_cliente':d.get('conhecimento_cliente',{}),'alegacoes':d.get('alegacoes',[]),
                         'tecnicas':fund.get('tecnicas',[]),'intersecao':fund.get('intersecao',{})})
    if tipo=='criativo':
        rows=[]
        for art in d.get('criativos',[]):
            p=Path(art['arquivo']);p=p if p.is_absolute() else base/p
            if not p.is_file(): raise ValueError('Arquivo de criativo nao encontrado: '+str(p))
            rows.append({'arquivo':art['arquivo'],'sha256':hash_arquivo(p),'ordem':art.get('ordem')})
        return hash_json({'arquivos':rows,'copy_hash':snapshot(d,'copy',base)})
    raise ValueError('Tipo de aprovacao desconhecido.')

def aprovado(d,tipo,base):
    a=d.get('aprovacoes',{}).get(tipo,{})
    try: current=snapshot(d,tipo,base)
    except (ValueError,KeyError):return False
    return bool(a.get('aprovado_por') and a.get('evidencia') and a.get('aprovado_em') and a.get('hash')==current)

def validar(d,base,agendar=False,agora=None):
    errors=[];warnings=[]
    for key in ['cliente_id','peca_id','plano','copy','formato','hipotese']:
        if not d.get(key):errors.append('Campo ausente: '+key)
    f=d.get('formato',{})
    for key in ['suporte','visual','estrutura','elementos_fixos','elementos_variaveis','referencia_url','referencia_inspecionada','adaptacao_marca']:
        if key not in f or f[key] in (None,'',[]): errors.append('Formato incompleto: '+key)
    if f.get('referencia_inspecionada') is not True:errors.append('Referencia ainda nao inspecionada.')
    if not str(f.get('referencia_url','')).startswith(('https://','http://')):errors.append('Referencia precisa de URL verificavel.')
    h=d.get('hipotese',{})
    for key in ['pergunta','mecanismo','metrica_primaria','comparacao','janela','decisao','fundamento']:
        if not h.get(key):errors.append('Hipotese incompleta: '+key)
    if not d.get('copy',{}).get('legenda'):errors.append('Legenda ausente.')
    if not d.get('copy',{}).get('criativo') and not d.get('copy',{}).get('roteiro'):errors.append('Texto de criativo ou roteiro ausente.')
    if d.get('pendencias_criticas'):errors.append('Ha pendencias criticas: '+str(d['pendencias_criticas']))
    for claim in d.get('alegacoes',[]):
        if claim.get('estado')!='confirmada': errors.append('Alegacao factual nao confirmada: '+str(claim.get('texto','')))
        if not claim.get('fonte') or not claim.get('localizador'):errors.append('Alegacao sem evidencia rastreavel.')
    now=agora or dt.datetime.now(dt.timezone.utc)
    t=d.get('timing',{})
    if t.get('ativo'):
        for key in ['evento_em','consultado_em','valido_ate','ponte_marca','fonte_url']:
            if not t.get(key):errors.append('Timing incompleto: '+key)
        if t.get('valido_ate'):
            try:
                expires=dt.datetime.fromisoformat(t['valido_ate'])
                if expires.tzinfo is None:errors.append('Validade do timing sem fuso.')
                elif expires<=now:errors.append('Timing vencido: reavaliar pauta.')
            except ValueError:errors.append('Data de validade do timing invalida.')
    if agendar:
        errors.extend(erros_fundamentacao(d,agora=now))
        if d.get('fundamentacao',{}).get('revisao',{}).get('hash_copy')!=snapshot(d,'copy',base):
            errors.append('Revisao de fundamentacao pertence a outra versao da copy/evidencias.')
        for tipo in TIPOS:
            if not aprovado(d,tipo,base):errors.append('Aprovacao ausente ou desatualizada: '+tipo)
        if not d.get('criativos'):errors.append('Nenhum criativo final.')
        if not d.get('revisao_visual',{}).get('inspecionada'):errors.append('Exportacao final sem inspecao visual registrada.')
        if not d.get('revisao_editorial',{}).get('concluida'):errors.append('Revisao editorial nao concluida.')
        # Revisoes tambem precisam apontar a mesma versao aprovada.
        if d.get('revisao_editorial',{}).get('hash_copy')!=snapshot(d,'copy',base):errors.append('Revisao editorial de outra versao.')
        try: art_hash=snapshot(d,'criativo',base)
        except ValueError as exc:errors.append(str(exc));art_hash=None
        if not art_hash or d.get('revisao_visual',{}).get('hash_criativo')!=art_hash:errors.append('Revisao visual de outra versao.')
        a=d.get('agendamento',{})
        for key in ['profile_id','canais','scheduled_at','drive_root_id']:
            if not a.get(key):errors.append('Agendamento incompleto: '+key)
        if a.get('status_solicitado')!='pending_approval':errors.append('Usar pending_approval para aprovacao do cliente.')
        if a.get('scheduled_at'):
            try:
                when=dt.datetime.fromisoformat(a['scheduled_at'])
                if when.tzinfo is None:errors.append('Data de agendamento sem fuso.')
                elif when<=now:errors.append('Data de agendamento precisa ser futura.')
                if t.get('ativo') and t.get('valido_ate') and when>dt.datetime.fromisoformat(t['valido_ate']):errors.append('Agendamento depois da validade do timing.')
            except ValueError:errors.append('Data de agendamento invalida.')
    warnings.append('Validacao automatica nao substitui leitura, inspecao visual ou verificacao no mLabs.')
    return {'ok':not errors,'erros':errors,'avisos':warnings}

def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest='cmd',required=True)
    v=sp.add_parser('validar');v.add_argument('arquivo',type=Path);v.add_argument('--agendar',action='store_true')
    h=sp.add_parser('hash');h.add_argument('arquivo',type=Path);h.add_argument('tipo',choices=TIPOS)
    a=sp.add_parser('registrar-aprovacao');a.add_argument('arquivo',type=Path);a.add_argument('tipo',choices=TIPOS)
    a.add_argument('--por',required=True);a.add_argument('--evidencia',required=True)
    args=p.parse_args();d=ler(args.arquivo);base=args.arquivo.resolve().parent
    if args.cmd=='hash':print(snapshot(d,args.tipo,base));return
    if args.cmd=='validar':
        result=validar(d,base,args.agendar);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(0 if result['ok'] else 2)
    if not args.evidencia.strip() or not args.por.strip():p.error('Registrar aprovacao exige autoria e evidencia humana.')
    d.setdefault('aprovacoes',{})[args.tipo]={'aprovado_por':args.por,'evidencia':args.evidencia,
        'aprovado_em':dt.datetime.now(dt.timezone.utc).isoformat(),'hash':snapshot(d,args.tipo,base)}
    args.arquivo.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Aprovacao registrada para a versao atual. O registro nao autentica autoria humana.')

if __name__=='__main__':main()
