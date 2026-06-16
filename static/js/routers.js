document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('addRouterForm');
    if (!form) return;

    const saveBtn = document.getElementById('saveRouterBtn');
    const testBtn = document.getElementById('testConnectionBtn');
    const errorDiv = document.getElementById('form-error');

    function getFormData() {
        const data = Object.fromEntries(new FormData(form));
        data.port = parseInt(data.port) || 8728;
        data.use_ssl = form.querySelector('[name=use_ssl]').checked;
        return data;
    }

    saveBtn?.addEventListener('click', async () => {
        errorDiv.classList.add('d-none');
        try {
            await API.post('/api/routers/', getFormData());
            window.location.reload();
        } catch (err) {
            errorDiv.textContent = err.message;
            errorDiv.classList.remove('d-none');
        }
    });

    testBtn?.addEventListener('click', async () => {
        errorDiv.classList.add('d-none');
        testBtn.disabled = true;
        testBtn.textContent = 'Testando...';

        try {
            const saved = await API.post('/api/routers/', getFormData());
            const result = await API.post(`/api/routers/${saved.id}/test_connection/`);
            if (result.success) {
                alert(`Conexão OK! Identidade: ${result.identity}`);
            } else {
                alert(`Falha: ${result.error}`);
            }
        } catch (err) {
            errorDiv.textContent = err.message;
            errorDiv.classList.remove('d-none');
        } finally {
            testBtn.disabled = false;
            testBtn.textContent = 'Testar conexão';
        }
    });
});
