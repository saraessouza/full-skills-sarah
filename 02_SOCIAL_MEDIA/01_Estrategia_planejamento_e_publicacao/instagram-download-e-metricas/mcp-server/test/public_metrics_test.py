import importlib.util
from pathlib import Path
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

spec = importlib.util.spec_from_file_location('metrics', Path(__file__).resolve().parents[1] / 'scripts' / 'public-metrics.py')
metrics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metrics)


class PublicMetricsTest(unittest.TestCase):
    def test_views_aliases_preserve_zero_and_do_not_substitute_plays(self):
        counters = metrics.video_counters({'view_count': 0, 'video_view_count': 99, 'play_count': 180})
        self.assertEqual(counters['views'], 0)
        self.assertEqual(counters['views_field'], 'view_count')
        self.assertEqual(counters['plays'], 180)
        counters = metrics.video_counters({'video_view_count': 150, 'video_play_count': 200})
        self.assertEqual(counters['views'], 150)
        self.assertEqual(counters['views_field'], 'video_view_count')
        self.assertIsNone(metrics.video_counters({'play_count': 200})['views'])

    def test_hidden_views_and_non_video_posts_have_explicit_availability(self):
        self.assertEqual(metrics.video_counters({'view_count': 50, 'like_and_view_counts_disabled': True})['views_status'], 'hidden')
        image = metrics.product_metrics({'media_type': 1, 'view_count': 999}, 'url')
        self.assertIsNone(image['views'])
        self.assertEqual(image['views_status'], 'not_applicable')

    def test_hidden_likes_are_unknown_and_zero_comments_are_retained(self):
        post = metrics.product_metrics({'pk': 123, 'like_count': 42, 'comment_count': 0,
                                        'like_and_view_counts_disabled': True, 'media_type': 8}, 'https://www.instagram.com/p/test/')
        self.assertIsNone(post['likes'])
        self.assertEqual(post['comments'], 0)
        self.assertEqual(post['media_type'], 'CAROUSEL')
        self.assertIsNone(post['shares'])

    def test_missing_and_negative_counters_are_not_zero(self):
        post = metrics.product_metrics({'like_count': -1, 'comment_count': None}, 'url')
        self.assertIsNone(post['likes'])
        self.assertIsNone(post['comments'])
        self.assertIsNone(metrics.counter(True))


if __name__ == '__main__':
    unittest.main()
