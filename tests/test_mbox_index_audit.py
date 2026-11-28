import unittest

from mbox_index_audit import audit


class MboxAuditTests(unittest.TestCase):
    def test_two_messages(self):
        text = "From a@example.test Sat Jan  1 00:00:00 2022\nSubject: One\n\nBody\nFrom b@example.test Sun Jan  2 00:00:00 2022\nFrom: b@example.test\n\nSecond\n"
        self.assertEqual(audit(text), [])

    def test_no_separator(self):
        self.assertIn("no mbox From_ separator", audit("Subject: nowhere\n\nbody\n")[0])

    def test_missing_header_body_separator(self):
        result = audit("From a@example.test date\nSubject: no blank line\n")
        self.assertTrue(any("missing header/body separator" in issue for issue in result))

    def test_malformed_header(self):
        result = audit("From a@example.test date\nnot-a-header\n\nbody\n")
        self.assertTrue(any("malformed header" in issue for issue in result))

    def test_orphan_continuation(self):
        result = audit("From a@example.test date\n continuation\n\nbody\n")
        self.assertTrue(any("continuation has no preceding" in issue for issue in result))


if __name__ == "__main__":
    unittest.main()
