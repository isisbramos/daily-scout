import json
import unittest
from collections import Counter

from report_email import render, snapshot


class ReportEmailTest(unittest.TestCase):
    def panel(self, counts):
        editions = [dict(edition=str(i), date="2026-01-01", feedback_score={"fire": n},
                         main_find={"title": f"<item{i}>"}) for i, n in enumerate(counts)]
        content = dict(date_range=["2026-01-01"] * 2, themes=Counter(), sources=Counter(),
                       never_used_sources=[], n_enabled_sources=0, repeats=[])
        data = snapshot(editions, content, {}, {"totals": {}}, {}, [], "texto", "report.md")
        return json.loads(json.dumps(data))

    def test_ties(self):
        panel = self.panel([2, 2, 1, 2])
        _, plain, body = render(panel)
        self.assertEqual(plain, "texto")
        self.assertEqual(body.count("2 votos"), 3)
        self.assertNotIn("item2", body)
        self.assertIn("&lt;item0&gt;", body)
        self.assertIn("4 de 4", body)

    def test_missing(self):
        body = render(self.panel([0]))[2]
        self.assertIn("Sem votos", body)
        self.assertIn("Sem avaliações", body)

    def test_decision(self):
        data = self.panel([1])
        data["decision"] = dict(P=79, T=31, C=35)
        data.update(avg=3, scores=[["001", 3]], dimensions=[["Tom", 4]])
        body = render(data)[2]
        self.assertIn("54%", body)
        self.assertIn("79 de 145", body)
        self.assertIn("Tom", body)
