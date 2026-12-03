"""Local development launcher: prepare data, then run the web server and the worker together.

Usage: python scripts/dev.py [--no-browser]
Stop with Ctrl+C. Not for production (see scripts/serve.py).
"""
import argparse
import http.client
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = '127.0.0.1:8000'


def running_state():
    """'ready' or 'partial' when this program already answers at ADDRESS, otherwise None."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never via a proxy
    try:
        try:
            with opener.open(f'http://{ADDRESS}/healthz/', timeout=3) as response:
                body = response.read(200)
        except urllib.error.HTTPError as exc:
            body = exc.read(200)
        status = json.loads(body).get('status')
    except (OSError, http.client.HTTPException, ValueError, AttributeError):
        return None
    return {'ok': 'ready', 'unavailable': 'partial'}.get(status)


def has_account():
    sys.path.insert(0, str(ROOT))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    from django.db import connections
    try:
        return get_user_model().objects.exists()
    finally:
        connections.close_all()


def create_first_account():
    """Run the interactive account prompt; False when the user cancels or it fails."""
    print('\n첫 로그인 계정을 만듭니다. 비밀번호는 입력해도 화면에 보이지 않습니다.\n')
    try:
        return subprocess.run([sys.executable, 'manage.py', 'createsuperuser']).returncode == 0
    except KeyboardInterrupt:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    state = running_state()
    if state == 'ready':
        print(f'이미 실행 중입니다: http://{ADDRESS}')
        if not args.no_browser:
            webbrowser.open(f'http://{ADDRESS}')
        return 0
    if state == 'partial':
        print('프로그램이 시작하는 중이거나 일부만 켜져 있습니다. 잠시 뒤 다시 실행하세요. '
              '계속 이 문구가 나오면 기존 실행 창을 닫고 다시 실행하세요.')
        return 1
    os.chdir(ROOT)
    os.environ.setdefault('AI_PN2_DATA_DIR', str(ROOT.parent / 'ai-pn2-data'))
    os.environ.setdefault('XDG_CACHE_HOME', str(Path(os.environ['AI_PN2_DATA_DIR']) / 'cache'))
    os.environ['AI_PN2_DEBUG'] = '1'

    def manage(*command):
        subprocess.run([sys.executable, *command], check=True)

    manage('scripts/prepare_data.py')
    manage('manage.py', 'migrate', '--noinput')
    manage('manage.py', 'check')
    if not has_account() and not create_first_account():
        print('\n계정을 만들지 않아 프로그램을 시작하지 않았습니다. start.cmd를 다시 실행하면 처음부터 입력할 수 있습니다.')
        return 1

    children = [subprocess.Popen([sys.executable, '-u', 'manage.py', 'runworker']),
                subprocess.Popen([sys.executable, '-u', 'manage.py', 'runserver', ADDRESS, '--noreload'])]
    try:
        time.sleep(3)
        if all(child.poll() is None for child in children):
            print(f'\n실행 중: http://{ADDRESS}  (종료: 이 창에서 Ctrl+C)\n')
            if not args.no_browser:
                webbrowser.open(f'http://{ADDRESS}')
        while all(child.poll() is None for child in children):
            time.sleep(.5)
        print('웹 서버 또는 작업자가 종료되었습니다. 위의 오류 내용을 확인하세요.', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        for child in children:
            try:
                child.wait(timeout=5)  # Ctrl+C reaches the children too; let them clean up.
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                child.terminate()
                child.wait()


if __name__ == '__main__':
    sys.exit(main())
