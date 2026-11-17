import unittest

from check_social_history import post_kind


class SocialSourceTests(unittest.TestCase):
    def test_individual_posts_are_distinguished_from_profiles_and_trends(self):
        self.assertEqual(post_kind('https://x.com/example/status/123'),'x_post')
        self.assertEqual(post_kind('https://bsky.app/profile/example.com/post/abc'),'bluesky_post')
        self.assertEqual(post_kind('https://www.linkedin.com/posts/example_abc'),'linkedin_post_or_authored_article')
        for url in ('https://x.com/example','https://x.com/i/trending/123',
                    'https://www.linkedin.com/in/example','https://www.linkedin.com/news/story/example',
                    'https://bsky.app/profile/example.com'):
            self.assertIsNone(post_kind(url))

    def test_lookalike_domains_are_rejected(self):
        for url in ('https://evillinkedin.com/posts/example',
                    'https://evilbsky.app/profile/example/post/abc',
                    'https://evilreddit.com/r/example/comments/abc'):
            self.assertIsNone(post_kind(url))

    def test_reddit_is_not_automatically_an_expert_forecast(self):
        self.assertEqual(post_kind('https://www.reddit.com/r/example/comments/abc/title'),
                         'reddit_discussion_unverified_author_expertise')


if __name__=='__main__':
    unittest.main()
