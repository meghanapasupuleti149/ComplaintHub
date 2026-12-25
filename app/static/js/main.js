/* ComplaintHub — Main JavaScript */

/* ── Theme Toggle ───────────────────────────────────────── */
const themeToggle = document.getElementById('themeToggle');
const themeIcon   = document.getElementById('themeIcon');
const html        = document.documentElement;

function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
    localStorage.setItem('ch-theme', theme);
    if (themeIcon) {
        themeIcon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    }
    // Update Chart.js defaults if charts exist
    if (window.Chart) {
        const textColor = theme === 'dark' ? '#94a3b8' : '#64748b';
        const gridColor = theme === 'dark' ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)';
        Chart.defaults.color = textColor;
        Chart.defaults.scale.grid = { color: gridColor };
    }
}

// Load saved theme
const savedTheme = localStorage.getItem('ch-theme') || 'light';
applyTheme(savedTheme);

if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        const current = html.getAttribute('data-theme');
        applyTheme(current === 'dark' ? 'light' : 'dark');
    });
}

/* ── Language Toggle ────────────────────────────────────── */
const lang = localStorage.getItem('ch-lang') || 'en';
const heroSubTe = document.getElementById('heroSubTe');
if (heroSubTe && lang === 'te') {
    heroSubTe.classList.remove('d-none');
}

/* ── Auto-dismiss Alerts ────────────────────────────────── */
document.querySelectorAll('.glass-alert').forEach(alert => {
    setTimeout(() => {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        if (bsAlert) bsAlert.close();
    }, 6000);
});

/* ── Password Visibility Toggle ─────────────────────────── */
function togglePassword(fieldId, iconId) {
    const field = document.getElementById(fieldId);
    const icon  = document.getElementById(iconId);
    if (!field || !icon) return;
    if (field.type === 'password') {
        field.type = 'text';
        icon.className = 'bi bi-eye-slash';
    } else {
        field.type = 'password';
        icon.className = 'bi bi-eye';
    }
}

/* ── Animate Stats on Load ──────────────────────────────── */
function animateCounters() {
    document.querySelectorAll('.stat-value, .stat-value-lg, .kpi-value').forEach(el => {
        const target = parseInt(el.textContent.replace(/\D/g, ''), 10);
        if (isNaN(target) || target === 0) return;
        let current = 0;
        const step = Math.max(1, Math.ceil(target / 40));
        const timer = setInterval(() => {
            current = Math.min(current + step, target);
            el.textContent = current;
            if (current >= target) clearInterval(timer);
        }, 30);
    });
}

/* ── Intersection Observer for Animations ───────────────── */
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('fade-in-up');
            observer.unobserve(entry.target);
        }
    });
}, { threshold: 0.1 });

document.querySelectorAll('.glass-card, .step-card, .category-card, .stat-card').forEach(el => {
    observer.observe(el);
});

/* ── Table Search (client-side quick filter) ────────────── */
function tableQuickFilter(inputId, tableId) {
    const input = document.getElementById(inputId);
    const table = document.getElementById(tableId);
    if (!input || !table) return;
    input.addEventListener('keyup', () => {
        const val = input.value.toLowerCase();
        table.querySelectorAll('tbody tr').forEach(row => {
            row.style.display = row.textContent.toLowerCase().includes(val) ? '' : 'none';
        });
    });
}

/* ── Confirm Dangerous Actions ──────────────────────────── */
document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
        if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
});

/* ── Loading Spinner on Form Submit ─────────────────────── */
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', () => {
        const btn = form.querySelector('[type="submit"]');
        if (btn && !btn.dataset.noLoader) {
            const originalHtml = btn.innerHTML;
            btn.disabled = true;
            if (!btn.innerHTML.includes('spinner')) {
                btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status"></span>Loading...`;
                setTimeout(() => {
                    btn.disabled = false;
                    btn.innerHTML = originalHtml;
                }, 8000); // fallback re-enable
            }
        }
    });
});

/* ── Tooltip Init ───────────────────────────────────────── */
document.querySelectorAll('[title]').forEach(el => {
    try { new bootstrap.Tooltip(el, { trigger: 'hover', placement: 'top' }); }
    catch (_) {}
});

/* ── Smooth Scroll to Anchor ─────────────────────────────── */
document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
        const target = document.querySelector(a.getAttribute('href'));
        if (target) {
            e.preventDefault();
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

/* ── Active Navlink ─────────────────────────────────────── */
const currentPath = window.location.pathname;
document.querySelectorAll('.nav-link.nav-pill').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
        link.style.background = 'rgba(99,102,241,0.1)';
        link.style.color = '#6366f1';
    }
});

/* ── Chart.js Global Defaults ───────────────────────────── */
if (window.Chart) {
    Chart.defaults.font.family = "'Inter', 'Segoe UI', sans-serif";
    Chart.defaults.font.size = 12;
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15,23,42,0.9)';
    Chart.defaults.plugins.tooltip.padding = 12;
    Chart.defaults.plugins.tooltip.cornerRadius = 10;
    Chart.defaults.plugins.tooltip.titleColor = '#fff';
    Chart.defaults.plugins.tooltip.bodyColor = '#94a3b8';
    Chart.defaults.animation.duration = 800;
    Chart.defaults.animation.easing = 'easeOutQuart';
}

/* ── Init ───────────────────────────────────────────────── */
window.addEventListener('load', () => {
    animateCounters();
    // Add loaded class to body for CSS transitions
    document.body.classList.add('loaded');
});

/* ── Ticket ID Auto-uppercase ───────────────────────────── */
const ticketInputs = document.querySelectorAll('input[name="ticket_id"]');
ticketInputs.forEach(input => {
    input.addEventListener('input', () => {
        input.value = input.value.toUpperCase();
    });
});
