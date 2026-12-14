"""블로그 — keep K3 · K4 · K5 · K6."""
from .support import BakeryTestCase

# 최신 순: (제목, 날짜와 글쓴이 줄)
POSTS_NEWEST_FIRST = [
    ('The Great Icelandic Baking Show', "March 21, 2019 by Lightnin' Hopkins"),
    ('Desserts with Benefits', 'Feb. 24, 2019 by Olivia Ava'),
    ('Bread and Circuses', 'Feb. 14, 2019 by Olivia Ava'),
    ('The Joy of (Baking) Soda', "Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson"),
    ('The Greatest Thing Since Sliced Bread', "Feb. 2, 2019 by Roberta Johnson, Lightnin' Hopkins"),
    ('Tracking Wild Yeast', 'Jan. 12, 2019 by Roberta Johnson'),
]
TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']

# 글 화면: 제목 → (slug, 글쓴이와 날짜 줄, 본문에 보이는 한 문장)
POST_DETAILS = {
    'Tracking Wild Yeast': (
        'wild-yeast', 'Roberta Johnson Jan. 12, 2019',
        'Yeasts are eukaryotic, single-celled microorganisms classified as members of the fungus kingdom.'),
    'Bread and Circuses': (
        'bread-circuses', 'Olivia Ava Feb. 14, 2019',
        'Heat is gradually transferred "from the surface of cakes, cookies, and breads to their centre.'),
    'The Great Icelandic Baking Show': (
        'icelandic-baking', "Lightnin' Hopkins March 21, 2019",
        'Four grain types dominated in the Nordic countries: barley and rye are the oldest; '
        'wheat and oats are more recent.'),
    'The Joy of (Baking) Soda': (
        'joy-baking-soda', "Lightnin' Hopkins Roberta Johnson Feb. 8, 2019",
        'Since it has long been known and is widely used, the salt has many related names such as '
        'baking soda, bread soda, cooking soda, and bicarbonate of soda.'),
    'The Greatest Thing Since Sliced Bread': (
        'sliced-bread', "Roberta Johnson Lightnin' Hopkins Feb. 2, 2019",
        'Sandwich breads are produced in many varieties, such as white, whole wheat, sourdough, rye, '
        'multigrain and others.'),
    'Desserts with Benefits': (
        'desserts-benefits', 'Olivia Ava Feb. 24, 2019',
        'Despite its name, it is in fact a cake, and not a pie.'),
}


class BlogTests(BakeryTestCase):

    def test_k03_posts_newest_first_with_date_and_authors(self):
        """K3 블로그를 열면 글이 최신 순으로 날짜 · 글쓴이와 함께 보인다."""
        blog = self.get_page(self.get_page('/').link_to('Blog'))
        expected = []
        for title, byline in POSTS_NEWEST_FIRST:
            expected += [title, byline]
        self.assertInOrder(expected, blog.text)
        # 목록의 글 링크도 이 순서 그대로 여섯 개다
        post_links = [text for text, href in blog.links
                      if href and href.startswith('/blog/') and not href.startswith('/blog/tags/')
                      and href.count('/') == 3]
        self.assertEqual(len(post_links), 6, post_links)
        for (title, byline), link_text in zip(POSTS_NEWEST_FIRST, post_links):
            self.assertTrue(link_text.startswith(title + ' '), link_text)
            self.assertTrue(link_text.endswith(byline), link_text)

    def test_k04_tag_buttons(self):
        """K4 블로그를 열면 태그 단추가 보인다."""
        blog = self.get_page('/blog/')
        self.assertEqual(blog.labels_from('baking', len(TAGS)), TAGS)

    def test_k05_tag_shows_only_its_posts_원본특이(self):
        """K5 태그 yeast를 누르면 그 태그의 글만 남는다.

        원본 특이: 순서가 날짜순이 아니다(blog/models.py get_posts에 정렬 없음) — 지금 순서를 지킨다.
        """
        blog = self.get_page('/blog/')
        tagged = self.get_page(blog.link_to('yeast'), follow=True)
        self.assertIn('Viewing all blog posts by yeast', tagged.text)
        self.assertInOrder(
            ['Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda'], tagged.text)
        for other in ['The Great Icelandic Baking Show', 'Desserts with Benefits',
                      'The Greatest Thing Since Sliced Bread']:
            self.assertNotIn(other, tagged.text)

    def test_k06_post_opens(self):
        """K6 글 제목을 누르면 글이 열린다(여섯 글 모두)."""
        blog = self.get_page('/blog/')
        for title, (slug, byline, sentence) in POST_DETAILS.items():
            with self.subTest(post=slug):
                href = blog.link_starting(title)
                self.assertEqual(href, f'/blog/{slug}/')
                post = self.get_page(href)
                self.assertIn(title, post.text)
                self.assertIn(byline, post.text)
                self.assertIn(sentence, post.text)
