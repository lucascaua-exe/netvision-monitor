let bandwidthChart, cpuLatencyChart;

async function loadRouterDetail() {
    try {
        const [metrics, charts, interfaces] = await Promise.all([
            API.get(`/api/routers/${ROUTER_ID}/metrics/`),
            API.get(`/api/routers/${ROUTER_ID}/charts/?hours=6`),
            API.get(`/api/routers/${ROUTER_ID}/interfaces/`),
        ]);

        if (metrics.live) {
            document.getElementById('live-cpu').textContent = (metrics.live.cpu_load || 0).toFixed(1) + '%';
            document.getElementById('live-latency').textContent = formatLatency(metrics.live.latency_ms);
            document.getElementById('live-rx').textContent = formatBandwidth(metrics.live.total_rx_rate);
            document.getElementById('live-tx').textContent = formatBandwidth(metrics.live.total_tx_rate);

            const statusEl = document.getElementById('router-status');
            if (statusEl && metrics.live.status) {
                statusEl.className = `badge status-badge status-${metrics.live.status} fs-6`;
                statusEl.textContent = metrics.live.status === 'online' ? 'Online' :
                    metrics.live.status === 'offline' ? 'Offline' : 'Desconhecido';
            }
        }

        renderCharts(charts);
        renderInterfaces(interfaces);
    } catch (err) {
        console.error('Erro ao carregar métricas:', err);
    }
}

function renderCharts(data) {
    const bwCtx = document.getElementById('bandwidthChart').getContext('2d');
    const cpuCtx = document.getElementById('cpuLatencyChart').getContext('2d');

    if (bandwidthChart) bandwidthChart.destroy();
    if (cpuLatencyChart) cpuLatencyChart.destroy();

    bandwidthChart = new Chart(bwCtx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: 'Download (RX)',
                    data: data.datasets.rx_rate,
                    borderColor: NETVISION.chart.rx,
                    backgroundColor: NETVISION.chart.rxFill,
                    fill: true,
                    tension: 0.3,
                },
                {
                    label: 'Upload (TX)',
                    data: data.datasets.tx_rate,
                    borderColor: NETVISION.chart.tx,
                    backgroundColor: NETVISION.chart.txFill,
                    fill: true,
                    tension: 0.3,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'bottom' } },
            scales: { y: { beginAtZero: true } },
        },
    });

    cpuLatencyChart = new Chart(cpuCtx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: 'CPU (%)',
                    data: data.datasets.cpu_load,
                    borderColor: NETVISION.chart.cpu,
                    backgroundColor: NETVISION.chart.cpuFill,
                    yAxisID: 'y',
                    tension: 0.3,
                },
                {
                    label: 'Latência (ms)',
                    data: data.datasets.latency_ms,
                    borderColor: NETVISION.chart.latency,
                    backgroundColor: NETVISION.chart.latencyFill,
                    yAxisID: 'y1',
                    tension: 0.3,
                },
            ],
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'bottom' } },
            scales: {
                y: { type: 'linear', position: 'left', beginAtZero: true, max: 100 },
                y1: { type: 'linear', position: 'right', beginAtZero: true, grid: { drawOnChartArea: false } },
            },
        },
    });
}

function renderInterfaces(interfaces) {
    const tbody = document.getElementById('interfaces-tbody');
    if (!interfaces.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-3">Nenhuma interface</td></tr>';
        return;
    }

    tbody.innerHTML = interfaces.map(i => `
        <tr>
            <td>${i.name}</td>
            <td>${i.interface_type || '—'}</td>
            <td>${i.is_running
                ? '<span class="badge bg-success">Ativa</span>'
                : '<span class="badge bg-secondary">Inativa</span>'}</td>
            <td>${formatBandwidth(i.rx_rate)}</td>
            <td>${formatBandwidth(i.tx_rate)}</td>
        </tr>
    `).join('');
}

document.addEventListener('DOMContentLoaded', () => {
    loadRouterDetail();
    setInterval(loadRouterDetail, 60000);

    document.getElementById('collectNowBtn')?.addEventListener('click', async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        try {
            await API.post(`/api/routers/${ROUTER_ID}/collect_now/`);
            setTimeout(loadRouterDetail, 3000);
        } catch (err) {
            alert(err.message);
        } finally {
            btn.disabled = false;
        }
    });
});
