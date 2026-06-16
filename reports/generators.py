import io
import logging
from datetime import datetime

from django.db.models import Avg, Max, Min
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from metrics.models import MetricSnapshot

logger = logging.getLogger(__name__)


def format_bytes(value: int) -> str:
    if value >= 1_000_000_000:
        return f'{value / 1_000_000_000:.2f} Gbps'
    if value >= 1_000_000:
        return f'{value / 1_000_000:.2f} Mbps'
    if value >= 1_000:
        return f'{value / 1_000:.2f} Kbps'
    return f'{value} bps'


def generate_pdf_report(report) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=20,
        textColor=colors.HexColor('#003B73'),
    )
    elements = []

    elements.append(Paragraph(report.title, title_style))
    elements.append(Paragraph(
        f'Período: {report.date_from.strftime("%d/%m/%Y %H:%M")} — '
        f'{report.date_to.strftime("%d/%m/%Y %H:%M")}',
        styles['Normal'],
    ))
    elements.append(Spacer(1, 20))

    snapshots = MetricSnapshot.objects.filter(
        timestamp__gte=report.date_from,
        timestamp__lte=report.date_to,
    )
    if report.router:
        snapshots = snapshots.filter(router=report.router)

    stats = snapshots.aggregate(
        avg_cpu=Avg('cpu_load'),
        max_cpu=Max('cpu_load'),
        avg_latency=Avg('latency_ms'),
        max_latency=Max('latency_ms'),
        min_latency=Min('latency_ms'),
        avg_rx=Avg('total_rx_rate'),
        avg_tx=Avg('total_tx_rate'),
    )

    elements.append(Paragraph('Resumo de Métricas', styles['Heading2']))
    elements.append(Spacer(1, 10))

    summary_data = [
        ['Métrica', 'Valor'],
        ['CPU Média', f'{stats["avg_cpu"] or 0:.1f}%'],
        ['CPU Máxima', f'{stats["max_cpu"] or 0:.1f}%'],
        ['Latência Média', f'{stats["avg_latency"] or 0:.1f} ms'],
        ['Latência Mínima', f'{stats["min_latency"] or 0:.1f} ms'],
        ['Latência Máxima', f'{stats["max_latency"] or 0:.1f} ms'],
        ['Banda RX Média', format_bytes(int(stats['avg_rx'] or 0))],
        ['Banda TX Média', format_bytes(int(stats['avg_tx'] or 0))],
        ['Total de Snapshots', str(snapshots.count())],
    ]

    table = Table(summary_data, colWidths=[8 * cm, 8 * cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003B73')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    if report.router:
        elements.append(Paragraph(f'Roteador: {report.router.name} ({report.router.host})', styles['Normal']))
    else:
        elements.append(Paragraph('Relatório consolidado de todos os roteadores', styles['Normal']))

    elements.append(Spacer(1, 10))
    elements.append(Paragraph(
        f'Gerado em {datetime.now().strftime("%d/%m/%Y %H:%M")} por {report.created_by.username}',
        styles['Italic'],
    ))

    doc.build(elements)
    return buffer.getvalue()
