"""문의 — keep K15 · K16 · K17 · K18."""
from django.apps import apps
from django.core import mail

from .support import BakeryTestCase

CONTACT = '/contact-us/'
GOOD = {
    'subject': 'Hello bakery',
    'your_name': 'Test Visitor',
    'your_email': 'visitor@example.com',
    'purpose': 'Question',
    'body': 'Do you bake rye on Sundays?',
}
THANKS = "Thanks! We've received your message and will get back to you shortly."


def submissions():
    return apps.get_model('wagtailforms', 'FormSubmission').objects


class ContactTests(BakeryTestCase):

    def test_k15_form_fields(self):
        """K15 문의 화면을 열면 입력 항목이 보인다(모두 필수 * 표시)."""
        page = self.get_page(self.get_page('/').link_to('Contact Us'))
        self.assertIn(
            'Subject * Your Name * Your Email * Purpose * Comment Question Feedback Body *', page.text)

    def test_k16_send_shows_thanks(self):
        """K16 문의를 채워 보내면 감사 화면이 뜬다."""
        page = self.post_page(CONTACT, GOOD)
        self.assertIn(THANKS, page.text)

    def test_k17_send_saves_record_and_makes_mail(self):
        """K17 문의를 보내면 문의 기록이 저장되고 알림 메일이 만들어진다."""
        before = submissions().count()
        self.post_page(CONTACT, GOOD)
        self.assertEqual(submissions().count(), before + 1)

        saved = submissions().order_by('-pk').first().get_data()
        for name, value in GOOD.items():
            self.assertEqual(saved[name], value, name)

        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.subject, 'Contact message from Wagtail Demo site')
        self.assertEqual(sent.from_email, 'you@example.com')
        self.assertEqual(sent.to, ['us@example.com'])

    def test_k18_bad_input_shows_form_again_without_saving(self):
        """K18 필수 항목을 비우거나 이메일을 틀리게 보내면 폼이 다시 나오고 기록이 늘지 않는다."""
        before = submissions().count()

        empty = self.post_page(CONTACT, {})
        self.assertIn('This field is required.', empty.text)
        self.assertNotIn(THANKS, empty.text)
        self.assertIn('Subject * Your Name * Your Email *', empty.text)

        bad_email = self.post_page(CONTACT, dict(GOOD, your_email='not-an-email'))
        self.assertNotIn(THANKS, bad_email.text)
        self.assertIn('Subject * Your Name * Your Email *', bad_email.text)

        self.assertEqual(submissions().count(), before)
        self.assertEqual(len(mail.outbox), 0)
