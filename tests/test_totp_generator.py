import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from totp_generator import decode_secret, hotp, main, seconds_remaining, totp, verify

# RFC 6238 test secret: ASCII "12345678901234567890" in Base32
SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"


class TotpTests(unittest.TestCase):
    def test_rfc6238_sha1_vectors(self):
        self.assertEqual(totp(SECRET, at=59, digits=8), "94287082")
        self.assertEqual(totp(SECRET, at=1111111109, digits=8), "07081804")
        self.assertEqual(totp(SECRET, at=1234567890, digits=8), "89005924")

    def test_rfc4226_hotp_counter_zero(self):
        self.assertEqual(hotp(decode_secret(SECRET), 0, digits=6), "755224")

    def test_secret_tolerates_spaces_dashes_lowercase(self):
        self.assertEqual(decode_secret("gezd gnbv-gy3t qojq"),
                         decode_secret("GEZDGNBVGY3TQOJQ"))
        self.assertEqual(totp(SECRET.lower(), at=59, digits=8), "94287082")

    def test_invalid_secret_rejected(self):
        with self.assertRaises(ValueError):
            decode_secret("not!base32!")
        with self.assertRaises(ValueError):
            decode_secret("   ")

    def test_verify_window(self):
        code = totp(SECRET, at=59)            # counter 1
        self.assertTrue(verify(SECRET, code, at=59))
        self.assertTrue(verify(SECRET, code, at=89))   # next step, window=1
        self.assertFalse(verify(SECRET, code, at=59 + 300))
        self.assertFalse(verify(SECRET, "000000", at=59))

    def test_seconds_remaining(self):
        self.assertEqual(seconds_remaining(at=59), 1)
        self.assertEqual(seconds_remaining(at=60), 30)

    def test_bad_digits_rejected(self):
        with self.assertRaises(ValueError):
            totp(SECRET, at=59, digits=5)

    def test_cli_generate_and_verify(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["--secret", SECRET, "--at", "59", "--digits", "8"]), 0)
        self.assertIn("94287082", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--secret", SECRET, "--at", "59", "--verify", "287082"]), 0)
            self.assertEqual(main(["--secret", SECRET, "--at", "59", "--verify", "000000"]), 1)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--secret", "!!", "--at", "59"]), 2)


if __name__ == "__main__":
    unittest.main()
