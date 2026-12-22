"""Read public aggregate counters only. Never returns cookies or comment/liker identities."""
import contextlib
import datetime
import http.cookiejar
import json
import os
import sys

from yt_dlp import YoutubeDL
from yt_dlp.extractor.instagram import InstagramIE
import instaloader
from public_reels import read_public_reels


class Captured(Exception):
    pass


class CapturePost(InstagramIE):
    def _extract_product(self, product_info, *args, **kwargs):
        self.product = product_info[0] if isinstance(product_info, list) else product_info
        raise Captured()


def counter(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def video_counters(product):
    hidden = product.get('like_and_view_counts_disabled', False)
    def first(fields):
        if hidden:
            return None, None
        for field in fields:
            value = counter(product.get(field))
            if value is not None:
                return value, field
        return None, None
    views, views_field = first(('view_count', 'video_view_count'))
    plays, plays_field = first(('play_count', 'video_play_count'))
    return {'views': views, 'views_field': views_field,
            'views_status': 'available' if views is not None else ('hidden' if hidden else 'unavailable'),
            'plays': plays, 'plays_field': plays_field}


def product_metrics(product, url):
    timestamp = product.get('taken_at')
    return {
        'url': url,
        'id': str(product.get('pk') or product.get('id') or ''),
        'username': (product.get('user') or {}).get('username'),
        'published_at': datetime.datetime.fromtimestamp(timestamp, datetime.timezone.utc).isoformat() if timestamp else None,
        'media_type': {1: 'IMAGE', 2: 'VIDEO', 8: 'CAROUSEL'}.get(product.get('media_type'), 'UNKNOWN'),
        'likes': None if product.get('like_and_view_counts_disabled') else counter(product.get('like_count')),
        'comments': counter(product.get('comment_count')),
        **(video_counters(product) if product.get('media_type') == 2 else
           {'views': None, 'views_field': None, 'views_status': 'not_applicable', 'plays': None, 'plays_field': None}),
        'saves': None,
        'shares': None,
        'reach': None,
        'source': 'instagram_public_via_yt_dlp',
    }


def posts(urls):
    options = {'quiet': True, 'no_warnings': True, 'socket_timeout': 15, 'retries': 0,
               'extractor_retries': 0, 'skip_download': True, 'cachedir': False}
    results = []
    reel_grids = {}
    # Separate result for every URL: one inaccessible post must not discard the batch.
    with YoutubeDL(options) as ydl:
        if os.environ.get('IG_METRICS_COOKIE_FILE'):
            jar = http.cookiejar.MozillaCookieJar(os.environ['IG_METRICS_COOKIE_FILE'])
            jar.load(ignore_discard=True, ignore_expires=False)
            for cookie in jar:
                if cookie.domain == 'instagram.com' or cookie.domain.endswith('.instagram.com'):
                    ydl.cookiejar.set_cookie(cookie)
        for url in urls:
            extractor = CapturePost(ydl)
            try:
                try:
                    extractor.extract(url)
                except Captured:
                    pass
                if not hasattr(extractor, 'product'):
                    raise RuntimeError('No public counters returned')
                product = extractor.product
                row = {'status': 'success', **product_metrics(product, url)}
                # The single-post response omits Reel views. The public profile
                # HTML contains the initial Reels grid's actual play_count.
                username = row.get('username')
                if product.get('product_type') == 'clips' and row['views'] is None and username:
                    if username not in reel_grids:
                        try:
                            reel_grids[username] = read_public_reels(username)
                        except ValueError:
                            reel_grids[username] = None
                    grid = reel_grids[username]
                    match = next((p for p in grid['posts'] if p['id'] == row['id']), None) if grid else None
                    if match:
                        for key in ['views', 'views_field', 'views_status', 'views_scope', 'views_source', 'plays', 'plays_field', 'views_is_approximate']:
                            row[key] = match[key]
                        row['views_observed_at'] = grid['observed_at']
                    else:
                        row['views_note'] = 'Reel not available in the initial public profile grid (up to 12). No count inferred.'
                results.append(row)
            except Exception:
                results.append({'status': 'error', 'url': url,
                                'error': 'Public post unavailable. It may require login, be restricted, or be rate limited.'})
    return {'posts': results}


def loader():
    instance = instaloader.Instaloader(quiet=True, max_connection_attempts=1, request_timeout=12)
    session = os.environ.get('IG_METRICS_SESSION_FILE')
    username = os.environ.get('IG_METRICS_SESSION_USERNAME')
    if session:
        if not username:
            raise RuntimeError('IG_METRICS_SESSION_USERNAME is required with IG_METRICS_SESSION_FILE')
        instance.load_session_from_file(username, session)
    elif os.environ.get('IG_METRICS_COOKIE_FILE'):
        jar = http.cookiejar.MozillaCookieJar(os.environ['IG_METRICS_COOKIE_FILE'])
        jar.load(ignore_discard=True, ignore_expires=False)
        for cookie in jar:
            if cookie.domain == 'instagram.com' or cookie.domain.endswith('.instagram.com'):
                instance.context._session.cookies.set_cookie(cookie)
        if username:
            instance.context.username = username
    return instance


def profile(username, sample_size):
    instance = loader()
    account = instaloader.Profile.from_username(instance.context, username)
    result = {'profile': {'username': account.username, 'id': str(account.userid),
                         'followers': counter(account.followers), 'following': counter(account.followees),
                         'posts_count': counter(account.mediacount), 'is_private': account.is_private,
                         'source': 'instagram_public_via_instaloader'}, 'posts': []}
    if sample_size:
        iterator = iter(account.get_posts())
        for _ in range(sample_size):
            try:
                post = next(iterator)
            except StopIteration:
                break
            # Accessors may populate full metadata; inspect the hidden-count flag afterwards.
            likes = counter(post.likes)
            comments = counter(post.comments)
            hidden = post._node.get('like_and_view_counts_disabled', False)
            result['posts'].append({
                'status': 'success', 'url': f'https://www.instagram.com/p/{post.shortcode}/',
                'id': str(post.mediaid), 'username': account.username,
                'published_at': post.date_utc.replace(tzinfo=datetime.timezone.utc).isoformat(),
                'media_type': {'GraphImage': 'IMAGE', 'GraphVideo': 'VIDEO', 'GraphSidecar': 'CAROUSEL'}.get(post.typename, 'UNKNOWN'),
                'likes': None if hidden else likes, 'comments': comments,
                **(video_counters({**post._node, 'video_view_count': post.video_view_count}) if post.is_video else
                   {'views': None, 'views_field': None, 'views_status': 'not_applicable', 'plays': None, 'plays_field': None}),
                'saves': None, 'shares': None, 'reach': None,
                'source': 'instagram_public_via_instaloader',
            })
    return result


def main():
    request = json.load(sys.stdin)
    # Libraries sometimes print diagnostics; the protocol channel must remain JSON-only.
    with contextlib.redirect_stdout(sys.stderr):
        if request['action'] == 'reel_views':
            result = read_public_reels(request['username'], request.get('sample_size', 12))
        elif request['action'] == 'posts':
            result = posts(request['urls'])
        else:
            result = profile(request['username'], request.get('sample_size', 0))
    result['observed_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print(json.dumps(result, ensure_ascii=True))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        # Avoid propagating response bodies, authenticated URLs or session details.
        print(json.dumps({'error': 'Public Instagram metrics unavailable. Instagram may require a viewer login, limit access, or omit the requested data. No Insights or account-owner token is used by public Reels collection.'}))
        sys.exit(1)
