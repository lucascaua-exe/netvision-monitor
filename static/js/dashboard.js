async function loadDashboard() {
    try {
        const summary = await API.get('/api/dashboard/summary/');
        document.getElementById('total-routers').textContent = summary.total_routers;
        document.getElementById('online-routers').textContent = summary.online_routers;
        document.getElementById('offline-routers').textContent = summary.offline_routers;
        document.getElementById('avg-latency').textContent = formatLatency(summary.avg_latency);
        document.getElementById('avg-cpu').textContent = (summary.avg_cpu || 0).toFixed(1) + '%';
        document.getElementById('total-rx').textContent = formatBandwidth(summary.total_bandwidth_rx);
        document.getElementById('total-tx').textContent = formatBandwidth(summary.total_bandwidth_tx);

        const routers = await API.get('/api/routers/');
        const tbody = document.getElementById('routers-tbody');

        if (!routers.results && Array.isArray(routers)) {
            renderRouters(routers, tbody);
        } else {
            renderRouters(routers.results || routers, tbody);
        }

        document.getElementById('last-update').textContent =
            'Atualizado às ' + new Date().toLocaleTimeString('pt-BR');
    } catch (err) {
        console.error('Erro ao carregar dashboard:', err);
    }
}

function renderRouters(routers, tbody) {
    if (!routers.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">Nenhum roteador cadastrado</td></tr>';
        return;
    }

    tbody.innerHTML = routers.map(r => `
        <tr>
            <td><a href="/routers/${r.id}/">${r.name}</a></td>
            <td>${r.host}</td>
            <td>${statusBadge(r.status)}</td>
            <td>${r.uptime || '—'}</td>
            <td>${r.last_seen ? new Date(r.last_seen).toLocaleString('pt-BR') : '—'}</td>
        </tr>
    `).join('');
}

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    setInterval(loadDashboard, 60000);
});
