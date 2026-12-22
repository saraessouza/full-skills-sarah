"""Collect a public profile's Reels for a dated audit; no login or Insights.

Uses the logged-out query advertised in the profile HTML and the public
post-root query used by yt-dlp. Stops on access/rate-limit errors.
"""
import concurrent.futures
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys
import threading
import time

from curl_cffi import requests
from public_reels import JsonScripts, profile_nodes, count

parser = argparse.ArgumentParser()
parser.add_argument('username')
parser.add_argument('directory')
parser.add_argument('--end-date', required=True, help='Last calendar day, YYYY-MM-DD, in Sao Paulo time')
parser.add_argument('--days', type=int, default=90)
args = parser.parse_args()
username, directory = args.username, args.directory
if not 1 <= args.days <= 366:
    raise ValueError('days must be 1–366')
if not re.fullmatch(r'[A-Za-z0-9_.]{1,30}', username):
    raise ValueError('Invalid username')
out = Path(directory)
out.mkdir(parents=True, exist_ok=True)
tz = dt.timezone(dt.timedelta(hours=-3))
last_day = dt.date.fromisoformat(args.end_date)
start = dt.datetime.combine(last_day - dt.timedelta(days=args.days - 1), dt.time(), tzinfo=tz)
end = dt.datetime.combine(last_day + dt.timedelta(days=1), dt.time(), tzinfo=tz)
observed_start = dt.datetime.now(dt.timezone.utc).isoformat()
session = requests.Session(impersonate='chrome')
response = session.get(f'https://www.instagram.com/{username}/reels/', timeout=20, allow_redirects=False)
response.raise_for_status()
html = response.text
lsd = re.search(r'\["LSD",\[\],\{"token":"([^"]+)"', html).group(1)
scripts = JsonScripts()
scripts.feed(html)
nodes = []
for script in scripts.scripts:
    try:
        nodes.extend(profile_nodes(json.loads(script)))
    except ValueError:
        pass
account = next(node for node in nodes if str(node.get('username', '')).lower() == username.lower())
if account.get('is_private') is not False:
    raise ValueError('Only public profiles supported')
connection = next(node['polaris_clips_connection'] for node in nodes
                  if 'polaris_clips_connection' in node and str(node.get('pk')) == str(account.get('pk')))
query_match = re.search(r'"queryID":"(\d+)","variables":\{[^}]+\},"queryName":"PolarisLoggedOutDesktopWWWProfileReelsTabContentQuery"', html)
if not query_match:
    raise ValueError('Public pagination query not advertised')
doc_id = query_match.group(1)
headers = {'X-IG-App-ID': '936619743392459', 'X-FB-LSD': lsd,
           'Referer': f'https://www.instagram.com/{username}/reels/'}
stop = threading.Event()
local = threading.local()


def query(doc, variables):
    if stop.is_set():
        raise RuntimeError('Stopped after an access or rate-limit error')
    if not hasattr(local, 'session'):
        local.session = requests.Session(impersonate='chrome', cookies=dict(session.cookies))
    response = local.session.post('https://www.instagram.com/api/graphql', headers=headers,
                                  data={'doc_id': doc, 'variables': json.dumps(variables),
                                        'lsd': lsd, 'fb_api_caller_class': 'RelayModern'}, timeout=20,
                                  allow_redirects=False)
    if response.status_code in (401, 403, 429) or 300 <= response.status_code < 400:
        stop.set()
        raise RuntimeError(f'Access/rate-limit HTTP {response.status_code}')
    if response.status_code != 200:
        raise RuntimeError(f'Public query HTTP {response.status_code}')
    text = response.text
    result = json.JSONDecoder().raw_decode(text[text.index('{'):])[0]
    # GraphQL may report an optional-field error while returning valid post
    # data. The caller verifies the required IDs and timestamp explicitly.
    if result.get('error') or (result.get('errors') and not result.get('data')):
        raise RuntimeError('Public query returned an error')
    return result.get('data') or {}


def metadata(row):
    try:
        data = query('27130156389949648', {'media_id': row['id']})
        product = (data.get('xig_polaris_media') or {}).get('if_not_gated_logged_out')
        if not product or str(product.get('pk')) != row['id']:
            raise RuntimeError('Public post metadata unavailable or mismatched')
        timestamp = product.get('taken_at')
        if not isinstance(timestamp, int):
            raise RuntimeError('Publication timestamp unavailable')
        published = dt.datetime.fromtimestamp(timestamp, tz)
        row.update(published_at=published.isoformat(), in_period=start <= published < end,
                   caption=(product.get('caption') or {}).get('text'),
                   duration_seconds=product.get('video_duration'), metadata_status='success')
        # Hiding likes must not turn Instagram's placeholder count into a real value.
        if not product.get('like_and_view_counts_disabled', False):
            row['likes'] = count(product.get('like_count'))
        return row
    except Exception as error:
        row.update(metadata_status='error', metadata_error=str(error), in_period=None)
        return row
    finally:
        time.sleep(0.25)


profile = {'username': username, 'name': account.get('full_name'), 'id': str(account.get('pk')), 'followers': count(account.get('follower_count')),
           'is_private': False, 'source': f'https://www.instagram.com/{username}/reels/'}
rows = []
previous = {}
if (out / 'coleta_publica.jsonl').exists():
    # splitlines() also splits U+2028/U+0085 inside valid JSON strings.
    # JSONL records are separated by literal LF characters only.
    for line in (out / 'coleta_publica.jsonl').read_text(encoding='utf-8').split('\n'):
        if not line.strip():
            continue
        item = json.loads(line)
        if item.get('metadata_status') == 'success':
            previous[item['id']] = item
seen = set()
seen_cursors = set()
older_pages = 0
coverage_complete = False
reason = None
try:
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for page_number in range(1, 251):
            pending = []
            for edge in connection.get('edges', []):
                node = edge.get('node') or {}
                identifier = str(node.get('pk') or '')
                code = node.get('code')
                if not identifier or identifier in seen or not code:
                    continue
                owner = node.get('user') or {}
                seen.add(identifier)
                views_hidden = (owner.get('user_dict') or {}).get('views_on_grid_status') == 'HIDE_VIEWS_ON_GRID'
                row = {'id': identifier, 'shortcode': code, 'url': f'https://www.instagram.com/reel/{code}/',
                       'views': None if views_hidden else count(node.get('play_count')),
                       'likes': None if node.get('like_and_view_counts_disabled') else count(node.get('like_count')),
                       'likes_hidden': bool(node.get('like_and_view_counts_disabled')),
                       'comments': count(node.get('comment_count')), 'pinned': bool(node.get('clips_tab_pinned_user_ids')),
                       'original_owner_id': str(owner.get('pk') or ''),
                       'coauthored_on_profile': owner.get('pk') is not None and str(owner['pk']) != profile['id'],
                       'source': 'instagram_public_logged_out_reels_grid', 'source_page': page_number,
                       'observed_at': dt.datetime.now(dt.timezone.utc).isoformat()}
                if identifier in previous:
                    row.update({key: previous[identifier][key] for key in ['published_at', 'caption', 'duration_seconds', 'metadata_status']})
                    row['in_period'] = start <= dt.datetime.fromisoformat(row['published_at']) < end
                    pending.append(pool.submit(lambda value: value, row))
                else:
                    pending.append(pool.submit(metadata, row))
            page_rows = [future.result() for future in pending]
            rows.extend(page_rows)
            with (out / 'coleta_publica.jsonl').open('a', encoding='utf-8') as stream:
                for row in page_rows:
                    stream.write(json.dumps(row, ensure_ascii=False) + '\n')
            dates = [row['published_at'] for row in page_rows if row.get('metadata_status') == 'success']
            print(json.dumps({'page': page_number, 'collected': len(rows), 'in_period': sum(row.get('in_period') is True for row in rows),
                              'metadata_errors': sum(row.get('metadata_status') == 'error' for row in rows),
                              'newest': max(dates) if dates else None, 'oldest': min(dates) if dates else None}), flush=True)
            if stop.is_set():
                reason = 'access_or_rate_limit'
                break
            non_pinned = [row for row in page_rows if not row['pinned']]
            entirely_old = bool(non_pinned) and all(row.get('published_at') and dt.datetime.fromisoformat(row['published_at']) < start for row in non_pinned)
            older_pages = older_pages + 1 if entirely_old else 0
            page_info = connection.get('page_info') or {}
            if older_pages >= 2:
                coverage_complete = True
                reason = 'crossed_period_start_with_two_complete_older_pages'
                break
            if not page_info.get('has_next_page'):
                coverage_complete = True
                reason = 'source_exhausted'
                break
            cursor = page_info.get('end_cursor')
            if not cursor or cursor in seen_cursors:
                reason = 'missing_or_repeated_cursor'
                break
            seen_cursors.add(cursor)
            data = query(doc_id, {'username': username, 'first': 12, 'after': cursor})
            connection = (data.get('xig_user_by_username') or {}).get('polaris_clips_connection')
            if not connection:
                reason = 'public_pagination_unavailable'
                break
        else:
            reason = 'page_cap_reached'
except Exception as error:
    reason = str(error)
finally:
    result = {'profile': profile, 'period': {'start_inclusive': start.isoformat(), 'end_exclusive': end.isoformat(), 'days': args.days,
              'timezone': 'America/Sao_Paulo', 'note': 'Current day observed only up to collection time'},
              'observed_start': observed_start, 'observed_end': dt.datetime.now(dt.timezone.utc).isoformat(),
              'coverage': {'pagination_complete_for_period': coverage_complete, 'stop_reason': reason,
                           'collected': len(rows), 'in_period': sum(row.get('in_period') is True for row in rows),
                           'undated': sum(row.get('metadata_status') != 'success' for row in rows)}, 'reels': rows}
    (out / 'dados_publicos.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'completed': result['coverage'], 'output': str(out / 'dados_publicos.json')}), flush=True)
