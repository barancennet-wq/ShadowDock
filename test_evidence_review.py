import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import evidence_review as er

ROOT = Path(__file__).resolve().parent


def record(identifier="one", kind="availability", status="pass"):
    return {"id": identifier, "kind": kind, "status": status}


def evidence(*records):
    return {"schema": 1, "records": list(records)}


class ReviewTests(unittest.TestCase):
    def test_summary(self):
        result = er.review(evidence(record(), record("two", "integrity", "unknown")))
        self.assertEqual(result["record_count"], 2)
        self.assertEqual(result["totals"], {"pass": 1, "fail": 0, "unknown": 1})
        self.assertEqual(result["counts"]["integrity"]["unknown"], 1)
        self.assertNotIn("one", json.dumps(result))

    def test_order_independent(self):
        a, b = record(), record("two", "configuration", "fail")
        self.assertEqual(er.review(evidence(a, b)), er.review(evidence(b, a)))

    def test_top_level(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review({"schema": 1, "records": [record()], "extra": 0})

    def test_schema_bool(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review({"schema": True, "records": [record()]})

    def test_schema_version(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review({"schema": 2, "records": [record()]})

    def test_empty(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence())

    def test_limit(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(*(record(str(i)) for i in range(er.MAX_RECORDS + 1))))

    def test_exact_limit_accepted(self):
        result = er.review(evidence(*(record(str(i)) for i in range(er.MAX_RECORDS))))
        self.assertEqual(result["record_count"], er.MAX_RECORDS)

    def test_id_collision_case(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record("A"), record("a")))

    def test_invalid_identifier(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record("../other")))

    def test_unicode_id(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record("á")))

    def test_large_id(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record("a" * 41)))

    def test_bad_kind(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record(kind=[])))

    def test_bad_status(self):
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(record(status="good")))

    def test_extra_record_field(self):
        r = record()
        r["detail"] = "extra"
        with self.assertRaises(er.InvalidEvidence):
            er.review(evidence(r))


class CliTests(unittest.TestCase):
    def run_file(self, raw):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "provided-file.json"
            p.write_bytes(raw)
            proc = subprocess.run([sys.executable, str(ROOT / "evidence_review.py"), str(p)],
                                  capture_output=True, text=True, timeout=5)
            self.assertEqual(p.read_bytes(), raw)
            self.assertNotIn(str(p), proc.stderr)
            return proc

    def test_synthetic_entry(self):
        proc = subprocess.run([sys.executable, str(ROOT / "evidence_review.py"),
                               str(ROOT / "synthetic-evidence.json")],
                              capture_output=True, text=True, timeout=5)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["totals"], {"pass": 2, "fail": 1, "unknown": 1})
        self.assertEqual(proc.stderr, "")

    def test_duplicate_keys(self):
        p = self.run_file(b'{"schema":1,"schema":1,"records":[]}')
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, "")

    def test_nested_duplicate_keys(self):
        p = self.run_file(b'{"schema":1,"records":[{"id":"a","id":"b","kind":"availability","status":"pass"}]}')
        self.assertEqual(p.returncode, 2)

    def test_bad_json(self):
        p = self.run_file(b"{")
        self.assertEqual(p.returncode, 2)
        self.assertNotIn("Traceback", p.stderr)

    def test_bad_utf8(self):
        self.assertEqual(self.run_file(b"\xff").returncode, 2)

    def test_size_limit(self):
        self.assertEqual(self.run_file(b" " * (er.MAX_BYTES + 1)).returncode, 2)

    def test_nonfinite(self):
        self.assertEqual(self.run_file(b'{"schema":NaN,"records":[]}').returncode, 2)

    def test_deep_input(self):
        self.assertEqual(self.run_file(b"[" * 5000 + b"]" * 5000).returncode, 2)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO not available")
    def test_refuse_fifo(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "pipe"
            os.mkfifo(p)
            r = subprocess.run([sys.executable, str(ROOT / "evidence_review.py"), str(p)],
                               capture_output=True, text=True, timeout=5)
            self.assertEqual(r.returncode, 2)
            self.assertIn("regular file", r.stderr)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "absent.json"
            r = subprocess.run([sys.executable, str(ROOT / "evidence_review.py"), str(p)],
                               capture_output=True, text=True, timeout=5)
            self.assertEqual(r.returncode, 2)
            self.assertNotIn(str(p), r.stderr)


if __name__ == "__main__":
    unittest.main()
