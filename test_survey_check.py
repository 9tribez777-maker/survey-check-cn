import unittest
from io import StringIO
from survey_check import check


class SurveyTests(unittest.TestCase):
    def audit(self, data, **kwargs):
        return list(check(StringIO(data), "id", ["Q"], **kwargs))

    def test_limits_and_leading_zero(self):
        self.assertEqual(self.audit("id,Q\n01,0\n1,7", low=0, high=7), [])

    def test_duplicate_and_missing(self):
        self.assertEqual(self.audit("id,Q\nx,1\n x ,\n,6"), [
            (3, "id", "重复编号，首次出现于记录 2"), (3, "Q", "漏答"),
            (4, "id", "缺少编号"), (4, "Q", "超出范围")])

    def test_structure(self):
        for data in ["", "id,Q", "id,Q,Q\na,1,2", "id,R\na,1"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.audit(data)

    def test_bad_rows(self):
        issues = self.audit('id,Q\n"a,b",3\nb\nc,2.5\nd,--1')
        self.assertEqual([i[0] for i in issues], [3, 4, 5])
