const STATUS_LABELS = {
    pending: 'Pendente',
    generating: 'Gerando...',
    ready: 'Pronto',
    failed: 'Falhou',
};

const STATUS_CLASSES = {
    pending: 'bg-secondary',
    generating: 'bg-warning text-dark',
    ready: 'status-online',
    failed: 'bg-danger',
};

async function loadReports() {
    try {
        const data = await API.get('/api/reports/');
        const reports = data.results || data;
        const tbody = document.getElementById('reports-tbody');

        if (!reports.length) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted py-4">Nenhum relatório gerado</td></tr>';
            return;
        }

        tbody.innerHTML = reports.map(r => `
            <tr>
                <td>${r.title}</td>
                <td>${r.report_type}</td>
                <td>${r.router_name || 'Todos'}</td>
                <td>${new Date(r.date_from).toLocaleDateString('pt-BR')} — ${new Date(r.date_to).toLocaleDateString('pt-BR')}</td>
                <td><span class="badge ${STATUS_CLASSES[r.status]}">${STATUS_LABELS[r.status]}</span></td>
                <td>
                    ${r.file_url
                        ? `<a href="${r.file_url}" class="btn btn-sm btn-outline-primary" target="_blank"><i class="bi bi-download"></i> PDF</a>`
                        : '<span class="text-muted">—</span>'}
                </td>
            </tr>
        `).join('');
    } catch (err) {
        console.error('Erro ao carregar relatórios:', err);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    loadReports();
    setInterval(loadReports, 10000);

    const now = new Date();
    const weekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
    const form = document.getElementById('newReportForm');
    form.querySelector('[name=date_from]').value = weekAgo.toISOString().slice(0, 16);
    form.querySelector('[name=date_to]').value = now.toISOString().slice(0, 16);

    document.getElementById('generateReportBtn')?.addEventListener('click', async () => {
        const errorDiv = document.getElementById('report-error');
        errorDiv.classList.add('d-none');

        const formData = new FormData(form);
        const payload = {
            title: formData.get('title'),
            report_type: formData.get('report_type'),
            date_from: new Date(formData.get('date_from')).toISOString(),
            date_to: new Date(formData.get('date_to')).toISOString(),
        };

        const routerId = formData.get('router');
        if (routerId) payload.router = parseInt(routerId);

        try {
            await API.post('/api/reports/', payload);
            bootstrap.Modal.getInstance(document.getElementById('newReportModal')).hide();
            form.reset();
            loadReports();
        } catch (err) {
            errorDiv.textContent = err.message;
            errorDiv.classList.remove('d-none');
        }
    });
});
