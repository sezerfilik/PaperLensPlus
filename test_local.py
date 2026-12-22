import json,unittest
from unittest.mock import patch
from analysis_local import explain
class LocalTest(unittest.TestCase):
    @patch('analysis_local.requests.post')
    def test_grounding(self,post):
        sentence='This is an observational study.'
        for quote in (sentence,'Fabricated evidence.'):
            post.return_value.json.return_value={'message':{'content':json.dumps(dict(tasarim='A',orneklem='B',bulgu='C',kanit=quote))}}
            self.assertEqual(explain('Test',sentence)['kanit']==sentence,quote==sentence)
