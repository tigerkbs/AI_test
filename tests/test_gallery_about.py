"""갤러리 · 소개 — keep K19 · K20."""
from .support import BakeryTestCase

GALLERY = ['Breads 1', 'Breads 2', 'Breads 3', 'Breads 4', 'Breads 5', 'Breads 6',
           'Yeast', 'Bedouins', 'Ølandshvedebrød', 'Soda Bread', 'Sandwich Bread']


class GalleryAboutTests(BakeryTestCase):

    def test_k19_gallery_pictures_in_order(self):
        """K19 갤러리를 열면 그림이 같은 순서로 보인다."""
        page = self.get_page(self.get_page('/').link_to('Gallery'))
        self.assertEqual(
            page.between('Some of our best-baked images, from around the world.', 'Copyright'),
            ' '.join(GALLERY))

    def test_k20_about_text(self):
        """K20 About을 열면 소개 글이 보인다."""
        page = self.get_page(self.get_page('/').link_to('About'))
        self.assertIn('Welcome to the Wagtail Demo Site!', page.text)
