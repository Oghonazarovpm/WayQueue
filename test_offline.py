import subprocess
import sys
import unittest
from pathlib import Path


class OfflineExampleTest(unittest.TestCase):
    def test_offline_example(self):
        root = Path(__file__).resolve().parent
        expected = (
            "t=10: attempt 1: simulated failure\n"
            "t=29: no job ready\n"
            "t=30: attempt 2: simulated success: Class starts soon\n"
            "t=31: no job ready\n"
        )
        # Every invocation uses a fresh temporary database, not the user's data.
        for _ in range(2):
            result = subprocess.run(
                [sys.executable, "-B", "-W", "error::ResourceWarning",
                 "-m", "examples.offline"],
                cwd=root, capture_output=True, text=True, timeout=10, check=True,
            )
            self.assertEqual(result.stdout, expected)
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
