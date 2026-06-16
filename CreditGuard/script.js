document.addEventListener('DOMContentLoaded', () => {
    // ── Elementos ──────────────────────────────────────────────
    const form          = document.getElementById('predictionForm');
    const steps         = Array.from(document.querySelectorAll('.form-step'));
    const stepLinks     = Array.from(document.querySelectorAll('.nav-link[data-step]'));
    const prevBtn       = document.getElementById('prevBtn');
    const nextBtn       = document.getElementById('nextBtn');
    const calculateBtn  = document.getElementById('calculateBtn');
    const resultSection = document.getElementById('resultSection');
    const resultIcon    = document.getElementById('resultIcon');
    const resultTitle   = document.getElementById('resultTitle');
    const resultDesc    = document.getElementById('resultDescription');
    const probValue     = document.getElementById('probValue');
    const progressFill  = document.getElementById('progressFill');
    const autoBtn       = document.getElementById('autoBtn');
    const clearBtn      = document.getElementById('clearBtn');
    const shutdownBtn   = document.getElementById('shutdownBtn');
    const themeToggle   = document.getElementById('themeToggle');
    const themeText     = document.getElementById('themeText');
    const themeIcon     = document.getElementById('themeIcon');
    const resetBtn      = document.getElementById('resetBtn');

    // ── Estado de paso actual ──────────────────────────────────
    let currentStep = 0;

    function goToStep(n) {
        steps[currentStep].classList.remove('active');
        stepLinks[currentStep].classList.remove('active');
        if (n > currentStep) stepLinks[currentStep].classList.add('done');

        currentStep = n;
        steps[currentStep].classList.add('active');
        stepLinks[currentStep].classList.add('active');
        stepLinks[currentStep].classList.remove('done');

        prevBtn.style.display  = currentStep === 0 ? 'none' : 'inline-flex';
        nextBtn.style.display  = currentStep === steps.length - 1 ? 'none' : 'inline-flex';
        calculateBtn.style.display = currentStep === steps.length - 1 ? 'inline-flex' : 'none';

        resultSection.classList.add('hidden');
    }

    nextBtn.addEventListener('click', () => {
        if (currentStep < steps.length - 1) goToStep(currentStep + 1);
    });

    prevBtn.addEventListener('click', () => {
        if (currentStep > 0) goToStep(currentStep - 1);
    });

    stepLinks.forEach((link, i) => {
        link.addEventListener('click', () => goToStep(i));
    });

    // Init
    goToStep(0);

    // ── Tema ───────────────────────────────────────────────────
    const moonSVG = `<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>`;
    const sunSVG  = `<circle cx="12" cy="12" r="5"/>
        <line x1="12" y1="1" x2="12" y2="3"/>
        <line x1="12" y1="21" x2="12" y2="23"/>
        <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>
        <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
        <line x1="1" y1="12" x2="3" y2="12"/>
        <line x1="21" y1="12" x2="23" y2="12"/>
        <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>
        <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>`;

    function setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('selected-theme', theme);
        const isDark = theme === 'dark';
        themeText.textContent = isDark ? 'Modo claro' : 'Modo oscuro';
        themeIcon.innerHTML = isDark ? sunSVG : moonSVG;
    }

    themeToggle.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        setTheme(current === 'dark' ? 'light' : 'dark');
    });

    setTheme(localStorage.getItem('selected-theme') || 'light');

    // ── Shutdown ───────────────────────────────────────────────
    shutdownBtn.addEventListener('click', async () => {
        if (confirm('¿Apagar el servidor API?')) {
            try {
                const res = await fetch('http://localhost:8002/shutdown', { method: 'POST' });
                if (res.ok) {
                    alert('El servidor se está apagando.');
                    shutdownBtn.disabled = true;
                }
            } catch {
                alert('No se pudo contactar con el servidor. Puede que ya esté apagado.');
            }
        }
    });

    // ── Limpiar ────────────────────────────────────────────────
    clearBtn.addEventListener('click', () => {
        form.reset();
        resultSection.classList.add('hidden');
        goToStep(0);
        stepLinks.forEach(l => l.classList.remove('done'));
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // ── Nueva evaluación ───────────────────────────────────────
    resetBtn.addEventListener('click', () => {
        resultSection.classList.add('hidden');
        form.reset();
        goToStep(0);
        stepLinks.forEach(l => l.classList.remove('done'));
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // ── Auto-generar datos ─────────────────────────────────────
    autoBtn.addEventListener('click', () => {
        const rand = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

        document.getElementById('LIMIT_BAL').value = rand(10000, 500000);
        document.getElementById('SEX').value       = rand(1, 2);
        document.getElementById('EDUCATION').value = rand(1, 4);
        document.getElementById('MARRIAGE').value  = rand(1, 3);
        document.getElementById('AGE').value        = rand(21, 65);

        ['PAY_0','PAY_2','PAY_3','PAY_4','PAY_5','PAY_6'].forEach(id => {
            document.getElementById(id).value = rand(-1, 2);
        });

        ['BILL_AMT1','BILL_AMT2','BILL_AMT3','BILL_AMT4','BILL_AMT5','BILL_AMT6'].forEach(id => {
            document.getElementById(id).value = rand(0, 80000);
        });

        ['PAY_AMT1','PAY_AMT2','PAY_AMT3','PAY_AMT4','PAY_AMT5','PAY_AMT6'].forEach(id => {
            document.getElementById(id).value = rand(0, 15000);
        });
    });

    // ── Enviar formulario ──────────────────────────────────────
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        calculateBtn.textContent = 'Analizando…';
        calculateBtn.disabled    = true;

        const formData = new FormData(form);
        const data     = {};
        formData.forEach((value, key) => { data[key] = parseFloat(value); });

        try {
            const res = await fetch('http://localhost:8002/predict', {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify(data),
            });

            if (!res.ok) throw new Error('Servidor no disponible');

            const result = await res.json();
            displayResult(result);
        } catch (err) {
            console.error(err);
            alert('Error al conectar con la API. Asegúrate de que el servidor FastAPI esté corriendo.');
        } finally {
            calculateBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
                stroke-linecap="round" stroke-linejoin="round" style="width:15px;height:15px">
                <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg> Analizar riesgo`;
            calculateBtn.disabled = false;
        }
    });

    // ── Mostrar resultado ──────────────────────────────────────
    function displayResult(result) {
        resultSection.classList.remove('hidden');

        const isDefault   = result.default_prediction === 1;
        const probability = (result.probability * 100).toFixed(1);

        if (isDefault) {
            resultSection.className = 'result-card danger-result';
            resultIcon.innerHTML    = '⚠️';
            resultIcon.style.background = 'rgba(220, 38, 38, 0.15)';
            resultTitle.textContent = 'Crédito denegado';
            resultDesc.textContent  = result.reason
                ? result.reason
                : 'El modelo predice que el cliente probablemente no realizará el pago el próximo mes.';
        } else {
            resultSection.className = 'result-card safe-result';
            resultIcon.innerHTML    = '✅';
            resultIcon.style.background = 'rgba(22, 163, 74, 0.15)';
            resultTitle.textContent = 'Bajo riesgo de incumplimiento';
            resultDesc.textContent  = 'El historial del cliente sugiere un comportamiento de pago estable.';
        }

        probValue.textContent      = `${probability}%`;
        progressFill.style.width   = `${probability}%`;
        progressFill.style.background =
            probability > 70 ? 'var(--danger)' :
            probability > 40 ? '#f59e0b' :
                               'var(--safe)';

        resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
});
