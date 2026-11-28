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
        for step, partition, revision, document in d["records"]:
            face_ids = {row[0] for row in d["face_documents"][document]}
            owned_cells = {key for key, owner, *_ in d["cells"] if partition == owner}
            touching = {row[0] for row in d["faces"][revision] if owned_cells.intersection(row[1:3])}
            self.assertEqual(face_ids, touching)
        fixed = {row[0]: row[-1] for row in a if row[3] == "flux"}
        self.assertLess(fixed["sea"], 0)
        self.assertNotIn("flux_override", calendar[-1])
        events = d["receipt_sequences"]["periodic_repair"]
        self.assertEqual(events[2][2], events[6][1])
        self.assertEqual(events[-1], events[6])
        incoming = {face[0]: face for face in d["face_documents"][events[3][-1]]}
        repaired = {face[0]: face for face in d["face_documents"][events[-2][-1]]}
        self.assertEqual(incoming.keys(), repaired.keys())
        self.assertEqual([key for key in incoming if incoming[key] != repaired[key]], ["periodic"])
        self.assertEqual(next(face for face in d["face_documents"]["west-1"] if face[0] == "periodic"),
                         repaired["periodic"])
