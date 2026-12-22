import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from public_reels import parse_public_reels


def page(private=False, hidden_views=False):
    account = {'pk': '42', 'id': '100', 'username': 'example', 'is_private': private,
               'follower_count': 1000, 'following_count': 20, 'has_any_clips': True}
    node = {'pk': '7', 'code': 'Reel1', 'play_count': 1642, 'like_count': 3,
            'comment_count': 0, 'like_and_view_counts_disabled': True,
            'user': {'pk': '42', 'user_dict': {'views_on_grid_status': 'HIDE_VIEWS_ON_GRID' if hidden_views else 'SHOW_VIEWS_ON_GRID'}}}
    requested = {'pk': '42', 'id': '100', 'polaris_clips_connection': {
        'edges': [{'node': node}, {'node': node}], 'page_info': {'has_next_page': True}}}
    unrelated = {'pk': '999', 'id': '999', 'polaris_clips_connection': {
        'edges': [{'node': {**node, 'code': 'Wrong', 'pk': '8', 'play_count': 99999999}}]}}
    return ''.join('<script type="application/json">' + json.dumps({'data': {'xig_user_by_username': value}}) + '</script>'
                   for value in [account, unrelated, requested])


class PublicReelsTest(unittest.TestCase):
    def test_coauthored_reel_in_verified_profile_grid_is_included(self):
        html = page().replace('"pk": "42", "user_dict"', '"pk": "777", "user_dict"')
        post = parse_public_reels(html, 'example')['posts'][0]
        self.assertTrue(post['coauthored_on_profile'])
        self.assertEqual(post['original_owner_id'], '777')
        self.assertEqual(post['views'], 1642)

    def test_hidden_likes_do_not_hide_visible_grid_views_and_unrelated_posts_are_ignored(self):
        result = parse_public_reels(page(), 'example')
        self.assertEqual(len(result['posts']), 1)
        post = result['posts'][0]
        self.assertEqual(post['views'], 1642)
        self.assertEqual(post['views_field'], 'play_count')
        self.assertIsNone(post['likes'])
        self.assertEqual(post['comments'], 0)
        self.assertTrue(result['scope']['has_more_in_source'])
        self.assertFalse(result['scope']['full_history'])

    def test_explicitly_hidden_grid_views_are_unknown(self):
        post = parse_public_reels(page(hidden_views=True), 'example')['posts'][0]
        self.assertIsNone(post['views'])
        self.assertEqual(post['views_status'], 'hidden')

    def test_private_wrong_profile_and_login_html_never_look_like_empty_success(self):
        for html, username in [(page(private=True), 'example'), (page(), 'other'), ('<html>Login</html>', 'example')]:
            with self.assertRaises(ValueError):
                parse_public_reels(html, username)


if __name__ == '__main__':
    unittest.main()
