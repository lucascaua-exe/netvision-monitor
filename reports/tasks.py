import logging
from datetime import timedelta
from io import BytesIO

from celery import shared_task
from django.core.files.base import ContentFile
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def generate_report_task(report_id: int) -> dict:
    from reports.generators import generate_pdf_report
    from reports.models import Report

    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        return {'error': 'Relatório não encontrado'}

    report.status = 'generating'
    report.save(update_fields=['status'])

    try:
        pdf_bytes = generate_pdf_report(report)
        filename = f'relatorio_{report.id}_{timezone.now().strftime("%Y%m%d_%H%M")}.pdf'
        report.file.save(filename, ContentFile(pdf_bytes), save=False)
        report.status = 'ready'
        report.save(update_fields=['file', 'status'])
        logger.info('Relatório %s gerado com sucesso', report.id)
        return {'report_id': report_id, 'success': True}
    except Exception as exc:
        report.status = 'failed'
        report.save(update_fields=['status'])
        logger.error('Erro ao gerar relatório %s: %s', report_id, exc)
        return {'report_id': report_id, 'success': False, 'error': str(exc)}
