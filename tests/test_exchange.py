"""保存在交换资料中的输入关系。"""

import json
from pathlib import Path
import unittest

import numpy as np


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "cases.json"


class ExchangeTest(unittest.TestCase):
    def test_sample_contract(self):
        d = json.loads(SAMPLE.read_text(encoding="utf-8"))
        a, b = d["faces"]["revA"], d["faces"]["revB"]
        self.assertNotEqual(a[1][3], b[1][3])
        self.assertNotIn("c", d["active_cells"]["revB"])
        self.assertEqual(d["records"][1][0], d["records"][-1][0])
        self.assertNotEqual(d["periodic_disagreement"]["value"], a[-2][-1])
        calendar = d["calendar"]["wet-dry"]
        self.assertEqual(calendar[2]["open_mass"].keys(), set(d["active_cells"]["revA"])-set(d["active_cells"]["revB"]))
        self.assertEqual(d["advance_requests"][1]["max_steps"], 1)
        self.assertGreater(calendar[1]["flux_override"]["sea"], 0)
