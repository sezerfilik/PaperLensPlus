import unittest
from unittest.mock import patch, Mock
from app import search, LimitedSession

class Adapter(unittest.TestCase):
    def test_results(self):
        page=Mock(content=b'<div class="gs_r"><h3 class="gs_rt"><a href="https://example.org/a">A cohort study</a></h3></div>')
        with patch.object(LimitedSession,'get',side_effect=[page,Mock(content=b'')]):
            self.assertEqual(search('cohort'),[dict(title='A cohort study',link='https://example.org/a')])
    def test_captcha(self):
        with patch.object(LimitedSession,'get',return_value=Mock(content=b'CAPTCHA')):
            self.assertEqual(search('cohort'),[])
