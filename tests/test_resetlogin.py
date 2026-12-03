import io
from unittest import mock

from django.contrib.auth import authenticate, get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from projects.models import LoginAttempt, Project

MODULE = 'projects.management.commands.resetlogin'


class ResetLoginTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('before', password='test-only-old-pass-111!')
        self.project = Project.objects.create(owner=self.user, name='유지할 프로젝트')

    def run_command(self, answers, passwords):
        with mock.patch(MODULE + '.input', side_effect=answers, create=True), \
                mock.patch(MODULE + '.getpass', side_effect=passwords):
            call_command('resetlogin', stdout=io.StringIO(), stderr=io.StringIO())
        self.user.refresh_from_db()

    def test_new_name_and_password_keep_projects_and_clear_failures(self):
        LoginAttempt.objects.create(key='x', failures=10, last_failure=timezone.now())
        self.run_command(['새아이디'], ['test-only-new-pass-222!'] * 2)
        self.assertEqual(self.user.username, '새아이디')
        self.assertIsNotNone(authenticate(username='새아이디', password='test-only-new-pass-222!'))
        self.project.refresh_from_db()
        self.assertEqual(self.project.owner, self.user)
        self.assertFalse(LoginAttempt.objects.exists())

    def test_enter_keeps_name_and_mismatch_asks_again(self):
        self.run_command([''], ['test-only-new-pass-222!', 'typo', 'test-only-new-pass-333!', 'test-only-new-pass-333!'])
        self.assertEqual(self.user.username, 'before')
        self.assertTrue(self.user.check_password('test-only-new-pass-333!'))

    def test_weak_password_needs_explicit_yes(self):
        self.run_command(['', 'n'], ['1234', '1234', 'test-only-new-pass-444!', 'test-only-new-pass-444!'])
        self.assertTrue(self.user.check_password('test-only-new-pass-444!'))
        self.run_command(['', 'y'], ['1234', '1234'])
        self.assertTrue(self.user.check_password('1234'))

    def test_cancel_changes_nothing(self):
        with self.assertRaises(CommandError):
            self.run_command(['changed'], KeyboardInterrupt)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, 'before')
        self.assertTrue(self.user.check_password('test-only-old-pass-111!'))
