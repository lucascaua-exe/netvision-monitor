from django.core.management.base import BaseCommand

from metrics.tasks import collect_router_metrics
from routers.models import MikrotikRouter


class Command(BaseCommand):
    help = 'Coleta métricas de todos os roteadores ativos (execução manual)'

    def add_arguments(self, parser):
        parser.add_argument('--router-id', type=int, help='ID de um roteador específico')
        parser.add_argument('--async', action='store_true', dest='run_async', help='Executar via Celery')

    def handle(self, *args, **options):
        router_id = options.get('router_id')
        run_async = options.get('run_async')

        if router_id:
            routers = MikrotikRouter.objects.filter(id=router_id, is_active=True)
        else:
            routers = MikrotikRouter.objects.filter(is_active=True)

        if not routers.exists():
            self.stdout.write(self.style.WARNING('Nenhum roteador ativo encontrado.'))
            return

        for router in routers:
            if run_async:
                collect_router_metrics.delay(router.id)
                self.stdout.write(f'Task enfileirada para {router.name}')
            else:
                result = collect_router_metrics(router.id)
                if result.get('success'):
                    self.stdout.write(self.style.SUCCESS(f'Métricas coletadas: {router.name}'))
                else:
                    self.stdout.write(self.style.ERROR(f'Falha em {router.name}: {result.get("error")}'))
