// PDPL Compliance Tool - Frontend JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(el) {
        return new bootstrap.Tooltip(el);
    });

    // Auto-dismiss alerts
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert-dismissible');
        alerts.forEach(function(alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Task status quick update
    document.querySelectorAll('.task-status-select').forEach(function(select) {
        select.addEventListener('change', function() {
            const taskId = this.dataset.taskId;
            const newStatus = this.value;
            if (taskId) {
                updateTaskStatus(taskId, newStatus);
            }
        });
    });

    // Compliance progress animation
    animateProgressBars();

    // Deadline countdown
    updateDeadlineCounts();
});

function updateTaskStatus(taskId, status) {
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
    fetch(`/compliance/tasks/${taskId}/update/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': csrfToken || '',
        },
        body: `status=${encodeURIComponent(status)}`,
    })
    .then(response => {
        if (response.ok) {
            showToast('Task updated successfully', 'success');
        } else {
            showToast('Failed to update task', 'danger');
        }
    })
    .catch(() => showToast('Network error', 'danger'));
}

function animateProgressBars() {
    document.querySelectorAll('.progress-bar').forEach(function(bar) {
        const targetWidth = bar.style.width;
        bar.style.width = '0%';
        bar.style.transition = 'width 1s ease-out';
        setTimeout(function() {
            bar.style.width = targetWidth;
        }, 100);
    });
}

function updateDeadlineCounts() {
    document.querySelectorAll('.deadline-countdown').forEach(function(el) {
        const deadline = new Date(el.dataset.deadline);
        const now = new Date();
        const diff = Math.ceil((deadline - now) / (1000 * 60 * 60 * 24));
        if (diff < 0) {
            el.textContent = Math.abs(diff) + ' days overdue';
            el.classList.add('text-danger');
        } else if (diff === 0) {
            el.textContent = 'Due today';
            el.classList.add('text-warning');
        } else {
            el.textContent = diff + ' days remaining';
        }
    });
}

function showToast(message, type) {
    const container = document.getElementById('toast-container') || createToastContainer();
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    container.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
    bsToast.show();
    toast.addEventListener('hidden.bs.toast', function() { toast.remove(); });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '1100';
    document.body.appendChild(container);
    return container;
}

// Form validation
function validateRequiredFields(form) {
    let valid = true;
    form.querySelectorAll('[required]').forEach(function(field) {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            valid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    return valid;
}

// Confirm dangerous actions
document.querySelectorAll('[data-confirm]').forEach(function(el) {
    el.addEventListener('click', function(e) {
        if (!confirm(this.dataset.confirm)) {
            e.preventDefault();
        }
    });
});
