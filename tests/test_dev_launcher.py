import contextlib
import io
import os
import socket
import subprocess
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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
                mock.patch.object(dev, 'running_state', return_value=None), \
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


class AlreadyRunningTests(unittest.TestCase):
    def launch(self, state, *argv):
        output = io.StringIO()
        with mock.patch('sys.argv', ['dev.py', *argv]), \
                mock.patch.object(dev, 'running_state', return_value=state), \
                mock.patch.object(dev.webbrowser, 'open') as browser, \
                mock.patch.object(dev.subprocess, 'run') as run, \
                mock.patch.object(dev.subprocess, 'Popen') as popen, contextlib.redirect_stdout(output):
            code = dev.main()
        run.assert_not_called()  # no migration or second server while one is running
        popen.assert_not_called()
        return code, browser, output.getvalue()

    def test_running_program_only_opens_the_browser(self):
        code, browser, output = self.launch('ready')
        self.assertEqual(code, 0)
        browser.assert_called_once_with('http://127.0.0.1:8000')
        self.assertIn('이미 실행 중', output)
        self.assertFalse(self.launch('ready', '--no-browser')[1].called)

    def test_partly_running_program_explains_and_stops(self):
        code, browser, output = self.launch('partial')
        self.assertEqual(code, 1)
        browser.assert_not_called()
        self.assertIn('일부만', output)


class RunningStateTests(unittest.TestCase):
    def state_of(self, code, body):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(code)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with mock.patch.object(dev, 'ADDRESS', f'127.0.0.1:{server.server_port}'):
                return dev.running_state()
        finally:
            server.shutdown()
            server.server_close()

    def test_recognises_this_program_only(self):
        self.assertEqual(self.state_of(200, b'{"status": "ok"}'), 'ready')
        self.assertEqual(self.state_of(503, b'{"status": "unavailable"}'), 'partial')
        for code, body in [(200, b'<html>other program</html>'), (404, b'not found'), (200, b'[1]')]:
            self.assertIsNone(self.state_of(code, body), body)

    def test_nothing_listening(self):
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        with mock.patch.object(dev, 'ADDRESS', f'127.0.0.1:{port}'):
            self.assertIsNone(dev.running_state())
