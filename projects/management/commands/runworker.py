import time
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from projects.models import Job, WorkerState
from projects.tasks import process_job
from projects.worker_runtime import JOB_SECONDS, AlreadyRunning, job_time_limit, single_instance_lock


class Command(BaseCommand):
    help = 'SQLite 개인용 단일 작업자. 웹과 별도 프로세스로 실행하세요.'

    def add_arguments(self, parser):
        parser.add_argument('--once', action='store_true', help='대기 작업을 처리한 뒤 종료')

    def handle(self, *args, **options):
        try:
            with single_instance_lock(settings.DATA_DIR / 'worker.lock'):
                self.work(options['once'])
        except AlreadyRunning as exc:
            raise CommandError('다른 작업자가 실행 중입니다.') from exc

    def work(self, once):
        Job.objects.filter(status='running').update(status='failed', finished_at=timezone.now(),
            error='이전 작업자가 중단되었습니다. 원본과 설정을 확인한 뒤 명시적으로 재시도하세요.')
        self.stdout.write(f'Worker ready (single process, {JOB_SECONDS}s/job, max 3 attempts).')
        try:
            while True:
                WorkerState.objects.update_or_create(pk=1, defaults={'last_seen': timezone.now()})
                job = Job.objects.filter(status='queued', attempts__lt=3).order_by('created_at').first()
                if job:
                    with job_time_limit(JOB_SECONDS):
                        ok = process_job(job.id)
                    self.stdout.write(f'{job.id}: {"succeeded" if ok else "failed"}')
                elif once:
                    break
                else:
                    time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            WorkerState.objects.filter(pk=1).delete()
