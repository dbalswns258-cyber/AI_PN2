from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from projects.models import LoginAttempt


class Command(BaseCommand):
    help = '로그인 아이디와 비밀번호를 다시 설정합니다. 기존 프로젝트와 도면은 유지됩니다.'

    def add_arguments(self, parser):
        parser.add_argument('--current', help='바꿀 계정의 현재 아이디 (계정이 여러 개일 때)')

    def handle(self, *args, **options):
        user = self.pick_user(options['current'])
        try:
            username = self.ask_username(user)
            password = self.ask_password(user, username)
        except (KeyboardInterrupt, EOFError) as exc:
            raise CommandError('취소했습니다. 아무것도 바꾸지 않았습니다.') from exc
        user.username = username
        user.set_password(password)
        user.save(update_fields=['username', 'password'])
        LoginAttempt.objects.all().delete()
        self.stdout.write(f'변경했습니다. 아이디 "{username}"와 새 비밀번호로 로그인하세요.')

    def pick_user(self, current):
        users = get_user_model().objects.order_by('pk')
        if current:
            users = users.filter(username=current)
        names = [user.username for user in users]
        if not names:
            raise CommandError('해당 계정이 없습니다. 계정이 하나도 없으면 start.cmd를 실행해 만드세요.')
        if len(names) > 1:
            raise CommandError(f'계정이 여러 개입니다: {", ".join(names)}. --current 아이디 로 지정하세요.')
        return users.get()

    def ask_username(self, user):
        model = get_user_model()
        while True:
            entered = input(f'새 아이디 (현재 "{user.username}", 그대로 두려면 Enter): ').strip() or user.username
            try:
                entered = model._meta.get_field('username').clean(entered, user)
            except ValidationError as exc:
                self.stderr.write(' '.join(exc.messages))
                continue
            if model.objects.exclude(pk=user.pk).filter(username=entered).exists():
                self.stderr.write('이미 사용 중인 아이디입니다.')
                continue
            return entered

    def ask_password(self, user, username):
        self.stdout.write('비밀번호는 입력해도 화면에 보이지 않습니다.')
        previous = user.username
        while True:
            password = getpass('새 비밀번호: ')
            if not password.strip():
                self.stderr.write('빈 비밀번호는 사용할 수 없습니다.')
                continue
            if password != getpass('새 비밀번호 다시 입력: '):
                self.stderr.write('두 입력이 다릅니다.')
                continue
            user.username = username  # compare the password against the new name
            try:
                validate_password(password, user)
            except ValidationError as exc:
                self.stderr.write('\n'.join(exc.messages))
                if input('그래도 이 비밀번호를 사용할까요? [y/N]: ').strip().lower() != 'y':
                    continue
            finally:
                user.username = previous
            return password
