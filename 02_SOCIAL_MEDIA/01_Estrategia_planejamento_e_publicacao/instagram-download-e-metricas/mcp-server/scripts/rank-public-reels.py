"""Rank a completed public-Reels audit; preserve incomplete-metric coverage."""
import bisect
import argparse
import csv
import datetime as dt
import json
from pathlib import Path
import statistics
import sys
import unicodedata

parser = argparse.ArgumentParser()
parser.add_argument('directory')
parser.add_argument('--display-name')
parser.add_argument('--titles-json')
args = parser.parse_args()
folder = Path(args.directory)
data = json.loads((folder / 'dados_publicos.json').read_text(encoding='utf-8'))
display_name = args.display_name or data['profile'].get('name') or data['profile']['username']
slug = ''.join(c if c.isalnum() else '_' for c in unicodedata.normalize('NFKD', display_name).encode('ascii', 'ignore').decode()).upper()
period_start = dt.datetime.fromisoformat(data['period']['start_inclusive']).strftime('%d/%m/%Y')
period_end = (dt.datetime.fromisoformat(data['period']['end_exclusive']) - dt.timedelta(days=1)).strftime('%d/%m/%Y')
rows = [dict(row) for row in data['reels'] if row.get('in_period') is True]
titles = json.loads(Path(args.titles_json).read_text(encoding='utf-8')) if args.titles_json else {}
for row in rows:
    row['title'] = titles.get(row['shortcode'], row['shortcode'])
view_rows = [row for row in rows if isinstance(row.get('views'), int)]
eligible = [row for row in view_rows if row['views'] > 0 and isinstance(row.get('comments'), int)]
if len(eligible) < 10:
    raise ValueError('Fewer than ten comparable videos; no top-ten ranking produced')
baseline = statistics.median(row['views'] for row in view_rows)
for row in rows:
    views = row.get('views')
    comments = row.get('comments')
    likes = row.get('likes')
    row['views_vs_period_median'] = views / baseline if views is not None and baseline else None
    row['comments_per_1000_views'] = comments / views * 1000 if views and comments is not None else None
    row['public_interactions'] = likes + comments if likes is not None and comments is not None else None
    row['public_engagement_views_pct'] = row['public_interactions'] / views * 100 if views and row['public_interactions'] is not None else None

# Identical comparison for every video, including those with hidden likes.
eligible = [row for row in rows if row['comments_per_1000_views'] is not None]
sorted_views = sorted(row['views'] for row in eligible)
sorted_rates = sorted(row['comments_per_1000_views'] for row in eligible)


def percentile(value, values):
    lower = bisect.bisect_left(values, value)
    upper = bisect.bisect_right(values, value)
    return (lower + (upper - lower - 1) / 2) / (len(values) - 1) * 100 if len(values) > 1 else 100


for row in eligible:
    row['views_percentile'] = percentile(row['views'], sorted_views)
    row['comments_rate_percentile'] = percentile(row['comments_per_1000_views'], sorted_rates)
    row['viral_signal_score'] = .7 * row['views_percentile'] + .3 * row['comments_rate_percentile']
ranked = sorted(eligible, key=lambda row: (row['viral_signal_score'], row['views']), reverse=True)
for rank, row in enumerate(ranked, 1):
    row['rank'] = rank
top = ranked[:10]
coverage = {**data['coverage'], 'videos_in_period': len(rows), 'videos_with_views': len(view_rows),
            'comparable_for_ranking': len(eligible), 'likes_visible': sum(row.get('likes') is not None for row in rows),
            'likes_unavailable': sum(row.get('likes') is None for row in rows),
            'coauthored_in_period': sum(bool(row.get('coauthored_on_profile')) for row in rows)}
methodology = {
    'profile': data['profile'], 'period': data['period'], 'observed_end': data['observed_end'], 'coverage': coverage,
    'median_public_views': baseline,
    'median_comments_per_1000_views': statistics.median(row['comments_per_1000_views'] for row in eligible),
    'ranking_formula': '0.70 * percentile(public views) + 0.30 * percentile(comments / public views)',
    'comment_rate_formula': 'comments / views * 1000',
    'public_engagement_formula_when_likes_visible': '(likes + comments) / views * 100',
    'interpretation': 'Custom comparative score for this dataset, not an Instagram metric or prediction of future virality.',
    'limitations': [
        'Public grid views are cumulative play_count snapshots, not reach or unique viewers.',
        'Public counters cannot distinguish boosted/paid distribution from organic distribution.',
        'Likes are hidden for part of the dataset. The common ranking uses comments per view, not fabricated total engagement.',
        'Comments include replies and can reflect keyword CTAs or automation; they are not proof of spontaneous sharing.',
        'No saves, shares, retention, watch time or historical follower counts were collected.',
        'Older videos had more time to accumulate views. This snapshot does not measure current growth velocity.',
        'Captions are source text; inferred content patterns are hypotheses until the videos themselves are reviewed.',
    ],
}
(folder / 'metodologia_e_cobertura.json').write_text(json.dumps(methodology, ensure_ascii=False, indent=2), encoding='utf-8')
public_top = [{key: value for key, value in row.items() if key != 'caption'} for row in top]
(folder / 'top10_sinais_virais.json').write_text(json.dumps({'methodology': methodology, 'top10': public_top}, ensure_ascii=False, indent=2), encoding='utf-8')
(folder / f'metricas_{len(rows)}_reels.json').write_text(json.dumps({'methodology': methodology, 'reels': [{key: value for key, value in row.items() if key != 'caption'} for row in rows]}, ensure_ascii=False, indent=2), encoding='utf-8')
fields = ['rank', 'title', 'shortcode', 'url', 'published_at', 'coauthored_on_profile', 'views', 'views_vs_period_median', 'likes', 'comments',
          'comments_per_1000_views', 'public_interactions', 'public_engagement_views_pct', 'viral_signal_score', 'source', 'observed_at']
for filename, records in [('ranking_completo.csv', ranked), ('top10_sinais_virais.csv', top)]:
    with (folder / filename).open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(records)


def fmt(value, decimals=0):
    if value is None:
        return 'indisponível'
    return f'{value:,.{decimals}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


lines = [f'# {display_name} — 10 Reels com sinais de viralização', '',
         f'**Período de publicação:** {period_start} a {period_end}, até a coleta. Fuso: America/Sao_Paulo.', '',
         f'**Cobertura:** {len(rows)} vídeos no período; {len(eligible)} comparáveis. Mediana: {fmt(baseline)} views públicas por Reel.',
         f'**Curtidas indisponíveis:** {coverage["likes_unavailable"]}. A fórmula usa a mesma base para todos: views e comentários por visualização.', '',
         '**Critério:** 70% do percentil de views + 30% do percentil de comentários/views. É um critério de seleção desta análise.', '',
         '| # | Vídeo | Data | Views | Vezes a mediana | Comentários | Comentários/1.000 views | Engajamento público/views |',
         '|---|---|---|---:|---:|---:|---:|---:|']
for row in top:
    label = row['title']
    date = dt.datetime.fromisoformat(row['published_at']).strftime('%d/%m')
    lines.append(f'| {row["rank"]} | [{label}]({row["url"]}) | {date} | {fmt(row["views"])} | {fmt(row["views_vs_period_median"], 1)}× | {fmt(row["comments"])} | {fmt(row["comments_per_1000_views"], 2)} | {fmt(row["public_engagement_views_pct"], 2)}' + ('%' if row['public_engagement_views_pct'] is not None else '') + ' |')
lines += ['', '## Como interpretar', '',
          'Engajamento público/views = (curtidas + comentários) / views × 100, somente quando os dois contadores estão disponíveis. O ranking comum usa comentários/views para manter a comparação possível nos vídeos com curtidas ocultas.', '',
          'Views acima da mediana e resposta proporcionalmente alta são sinais de desempenho relativo. Os contadores públicos não demonstram que a distribuição foi orgânica nem revelam compartilhamentos, retenção ou velocidade de crescimento.', '',
          f'**Cobertura:** leitura do período {"concluída" if coverage["pagination_complete_for_period"] else "parcial"}; vídeos sem data: {coverage["undated"]}.', '',
          'Os títulos resumem as legendas; os vídeos não foram analisados quadro a quadro.', '',
          'Fontes: grade pública de Reels do perfil e metadados públicos das publicações. Os links de cada vídeo estão na tabela e nos CSVs.']
(folder / f'TOP10_{slug}.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'coverage': coverage, 'median_views': baseline,
                  'top10': [{key: row.get(key) for key in ['rank', 'shortcode', 'url', 'published_at', 'views', 'views_vs_period_median', 'comments', 'comments_per_1000_views', 'likes', 'public_engagement_views_pct', 'viral_signal_score']} for row in top]}, ensure_ascii=True))
