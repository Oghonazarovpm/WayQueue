"""Run the documented recurring-reminder example against a fresh offline queue."""
from pathlib import Path
import unittest


class RecurringReminderExample(unittest.TestCase):
    def test_documented_example(self):
        readme = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
        section = readme.split("## Recurring reminder keys\n", 1)[1]
        snippet = section.split("```python\n", 1)[1].split("```", 1)[0]
        exec(compile(snippet, "README.md recurring reminder example", "exec"), {})
