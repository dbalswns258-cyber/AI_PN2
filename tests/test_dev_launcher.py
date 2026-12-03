import contextlib
import io
import os
import subprocess
import unittest
from unittest import mock

from scripts import dev


class FirstAccountTests(unittest.TestCase):
    def launch(self, account_outcome):
        """Run the launcher with no account yet; the account prompt ends as given."""
        def run(command, **kwargs):
            if command[-1] != 'createsuperuser':
                return subprocess.CompletedProcess(command, 0)
            if account_outcome is KeyboardInterrupt:
                raise KeyboardInterrupt
            return subprocess.CompletedProcess(command, account_outcome)

        output = io.StringIO()
        with mock.patch.dict(os.environ), mock.patch('sys.argv', ['dev.py', '--no-browser']), \
                mock.patch.object(dev.os, 'chdir'), mock.patch.object(dev, 'has_account', return_value=False), \
                mock.patch.object(dev.subprocess, 'run', side_effect=run), \
                mock.patch.object(dev.subprocess, 'Popen') as popen, contextlib.redirect_stdout(output):
            code = dev.main()
        return code, popen, output.getvalue()

    def test_cancelled_account_prompt_stops_with_a_message_and_starts_nothing(self):
        for outcome in (1, KeyboardInterrupt):
            with self.subTest(outcome=outcome):
                code, popen, output = self.launch(outcome)
                self.assertEqual(code, 1)
                popen.assert_not_called()
                self.assertIn('계정을 만들지 않아', output)

    def test_created_account_continues_to_start_both_services(self):
        with mock.patch.object(dev.time, 'sleep', side_effect=KeyboardInterrupt):
            code, popen, _ = self.launch(0)
        self.assertEqual(code, 0)
        self.assertEqual(popen.call_count, 2)
