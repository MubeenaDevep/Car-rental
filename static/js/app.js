/**
 * CarRental - Global JavaScript
 * Handles: theme, animations, form UX, mobile menu
 */

// ─── Theme ────────────────────────────────────────────────────────────────────
(function () {
    const saved = localStorage.getItem('cr-theme') || 'light';
    document.documentElement.setAttribute('data-theme', saved);
    const icon = document.getElementById('theme-icon');
    if (icon) icon.className = saved === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
})();

function toggleTheme() {
    const html  = document.documentElement;
    const isDark = html.getAttribute('data-theme') === 'dark';
    const next   = isDark ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    document.getElementById('theme-icon').className = isDark ? 'fas fa-moon' : 'fas fa-sun';
    localStorage.setItem('cr-theme', next);
}

// ─── User dropdown ────────────────────────────────────────────────────────────
function toggleDropdown() {
    document.getElementById('user-dropdown')?.classList.toggle('show');
}
document.addEventListener('click', e => {
    if (!e.target.closest('.user-menu')) {
        document.getElementById('user-dropdown')?.classList.remove('show');
    }
});

// ─── Auto-dismiss flash alerts ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    // Fade out alerts after 5s
    setTimeout(() => {
        document.querySelectorAll('.alert').forEach(el => {
            el.style.transition = 'opacity 0.5s, transform 0.5s';
            el.style.opacity    = '0';
            el.style.transform  = 'translateX(20px)';
            setTimeout(() => el.remove(), 500);
        });
    }, 5000);

    // Page fade-in
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.3s';
    requestAnimationFrame(() => { document.body.style.opacity = '1'; });

    // Mobile sidebar toggle
    const hamburger = document.getElementById('hamburger-btn');
    const sidebar   = document.getElementById('sidebar');
    if (hamburger && sidebar) {
        hamburger.addEventListener('click', () => sidebar.classList.toggle('open'));
    }

    // Confirm delete buttons
    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', e => {
            if (!confirm(btn.dataset.confirm)) e.preventDefault();
        });
    });

    // Button loading state on form submit
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', () => {
            const btn = form.querySelector('button[type="submit"]');
            if (btn && !btn.dataset.noLoading) {
                btn.classList.add('loading');
                const original = btn.innerHTML;
                btn.innerHTML  = '<span class="spinner"></span> Processing…';
                setTimeout(() => {
                    btn.classList.remove('loading');
                    btn.innerHTML = original;
                }, 8000); // fallback restore
            }
        });
    });

    // Table row click to navigate
    document.querySelectorAll('tr[data-href]').forEach(row => {
        row.style.cursor = 'pointer';
        row.addEventListener('click', () => {
            window.location.href = row.dataset.href;
        });
    });

    // Animate stat cards on load
    document.querySelectorAll('.stat-card').forEach((card, i) => {
        card.style.opacity    = '0';
        card.style.transform  = 'translateY(20px)';
        card.style.transition = `opacity 0.4s ${i * 0.08}s, transform 0.4s ${i * 0.08}s`;
        requestAnimationFrame(() => {
            card.style.opacity   = '1';
            card.style.transform = 'translateY(0)';
        });
    });

    // Animate car cards
    document.querySelectorAll('.car-card').forEach((card, i) => {
        card.style.opacity    = '0';
        card.style.transform  = 'translateY(24px)';
        card.style.transition = `opacity 0.4s ${i * 0.06}s, transform 0.4s ${i * 0.06}s`;
        requestAnimationFrame(() => {
            card.style.opacity   = '1';
            card.style.transform = 'translateY(0)';
        });
    });

    // Number counter animation for stat values
    document.querySelectorAll('.stat-value[data-count]').forEach(el => {
        const target = parseInt(el.dataset.count, 10);
        let current  = 0;
        const step   = Math.max(1, Math.ceil(target / 40));
        const timer  = setInterval(() => {
            current = Math.min(current + step, target);
            el.textContent = current.toLocaleString('en-IN');
            if (current >= target) clearInterval(timer);
        }, 30);
    });
});

// ─── Price range slider helper ────────────────────────────────────────────────
function syncRange(input, display, prefix = '₹') {
    if (display) display.textContent = prefix + parseInt(input.value).toLocaleString('en-IN');
}

// ─── Image preview on file select ────────────────────────────────────────────
document.addEventListener('change', e => {
    if (e.target.type === 'file' && e.target.accept?.includes('image')) {
        const file = e.target.files[0];
        if (!file) return;
        const preview = document.getElementById('image-preview');
        if (preview) {
            const reader = new FileReader();
            reader.onload = ev => {
                preview.src     = ev.target.result;
                preview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        }
    }
});

// ─── Booking form: sync end_date min with start_date ─────────────────────────
const startInput = document.getElementById('start_date');
const endInput   = document.getElementById('end_date');
if (startInput && endInput) {
    startInput.addEventListener('change', () => {
        if (startInput.value) {
            endInput.min = startInput.value;
            if (endInput.value && endInput.value <= startInput.value) {
                endInput.value = '';
            }
        }
    });
}

// ─── Utility: format currency ─────────────────────────────────────────────────
function formatINR(amount) {
    return '₹' + parseFloat(amount).toLocaleString('en-IN', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    });
}
