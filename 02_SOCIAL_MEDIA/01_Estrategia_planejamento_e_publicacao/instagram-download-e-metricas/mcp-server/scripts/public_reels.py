"""Read the initial Reels grid embedded in Instagram's public profile HTML.

No Insights, Graph access token, browser cookies or account ownership required.
Only the requested profile's polaris_clips_connection is accepted.
"""
import datetime
from html.parser import HTMLParser
import json
import re

from curl_cffi import requests


def count(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


class JsonScripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collecting = False
        self.chunks = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'script' and dict(attrs).get('type') == 'application/json':
            self.collecting = True
            self.chunks = []

    def handle_data(self, data):
        if self.collecting:
            self.chunks.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self.collecting:
            self.scripts.append(''.join(self.chunks))
            self.collecting = False


def profile_nodes(data):
    pending = [data]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            if isinstance(item.get('xig_user_by_username'), dict):
                yield item['xig_user_by_username']
            pending.extend(reversed(list(item.values())))
        elif isinstance(item, list):
            pending.extend(reversed(item))


def parse_public_reels(html, username, sample_size=12):
    if not re.fullmatch(r'[A-Za-z0-9_.]{1,30}', username):
        raise ValueError('Invalid public profile username')
    if not isinstance(sample_size, int) or not 1 <= sample_size <= 12:
        raise ValueError('Public Reel sample size must be 1–12')
    if len(html) > 8 * 1024 * 1024:
        raise ValueError('Public page exceeds size limit')
    parser = JsonScripts()
    parser.feed(html)
    nodes = []
    for script in parser.scripts:
        try:
            nodes.extend(profile_nodes(json.loads(script)))
        except (ValueError, RecursionError):
            continue
    account = next((node for node in nodes if str(node.get('username', '')).lower() == username.lower()), None)
    if account is None:
        raise ValueError('Public profile data unavailable; Instagram may require login or be limiting access')
    if account.get('is_private') is not False:
        raise ValueError('Only confirmed public Instagram profiles are supported')
    connection = next((node['polaris_clips_connection'] for node in nodes
                       if isinstance(node.get('polaris_clips_connection'), dict) and
                       ((account.get('pk') is not None and str(node.get('pk')) == str(account['pk'])) or
                        (account.get('id') is not None and str(node.get('id')) == str(account['id'])))), None)
    if connection is None and account.get('has_any_clips') is not False:
        raise ValueError('Public Reels grid unavailable; no view counts inferred')
    connection = connection or {'edges': [], 'page_info': {'has_next_page': False}}
    posts = []
    seen = set()
    for edge in connection.get('edges', []):
        node = edge.get('node', {})
        code = node.get('code')
        if not isinstance(code, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', code) or code in seen:
            continue
        owner = node.get('user') or {}
        seen.add(code)
        hidden = node.get('like_and_view_counts_disabled', False)
        # Hiding likes does not necessarily hide the Reels grid counter.
        # The public grid explicitly provides its own visibility setting.
        views_hidden = (owner.get('user_dict') or {}).get('views_on_grid_status') == 'HIDE_VIEWS_ON_GRID'
        plays = None if views_hidden else count(node.get('play_count'))
        posts.append({
            'status': 'success', 'url': f'https://www.instagram.com/reel/{code}/',
            'id': str(node.get('pk') or ''), 'username': username.lower(), 'media_type': 'REELS',
            'original_owner_id': str(owner.get('pk') or ''),
            'coauthored_on_profile': owner.get('pk') is not None and str(owner['pk']) != str(account.get('pk')),
            'likes': None if hidden else count(node.get('like_count')), 'comments': count(node.get('comment_count')),
            'views': plays, 'views_field': 'play_count',
            'views_status': 'available' if plays is not None else ('hidden' if views_hidden else 'unavailable'),
            'views_scope': 'public_reels_grid', 'views_source': 'instagram_public_profile_html',
            'plays': plays, 'plays_field': 'play_count', 'views_is_approximate': False,
            'source': 'instagram_public_profile_html',
        })
        if len(posts) >= sample_size:
            break
    return {
        'profile': {'username': username.lower(), 'id': str(account.get('pk') or ''),
                    'followers': count(account.get('follower_count')), 'following': count(account.get('following_count')),
                    'posts_count': count(account.get('all_media_count')), 'is_private': False,
                    'source': 'instagram_public_profile_html'},
        'posts': posts,
        'scope': {'type': 'initial_public_reels_grid_sample', 'full_history': False,
                  'sample_size_requested': sample_size, 'has_more_in_source': bool((connection.get('page_info') or {}).get('has_next_page')),
                  'source_url': f'https://www.instagram.com/{username.lower()}/reels/',
                  'note': 'Initial grid only, up to 12 Reels. Pinned Reels may affect ordering. Not all account Reels.'},
    }


def read_public_reels(username, sample_size=12):
    if not re.fullmatch(r'[A-Za-z0-9_.]{1,30}', username):
        raise ValueError('Invalid public profile username')
    url = f'https://www.instagram.com/{username}/reels/'
    try:
        # A fresh anonymous request; do not load any configured authentication.
        response = requests.get(url, timeout=15, impersonate='chrome', allow_redirects=False)
    except Exception:
        raise ValueError('Public Instagram page could not be read') from None
    if response.status_code == 429:
        raise ValueError('Instagram rate limited public access. Try later; no automatic retry was performed')
    if response.status_code != 200:
        raise ValueError(f'Public Instagram page unavailable (HTTP {response.status_code})')
    result = parse_public_reels(response.text, username, sample_size)
    result['observed_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return result
