const API = '/api';

function getToken() {
    return localStorage.getItem('access_token');
}

function authHeaders() {
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getToken()}`
    };
}

document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname === '/dashboard') {
        loadTasks();
        setupDragAndDrop();
        setupButtons();
        setupModalClose();
    }
});

async function loadTasks() {
    try {
        const response = await fetch(`${API}/tasks`, { headers: authHeaders() });
        if (response.status === 401 || response.status === 422) {
            window.location.href = '/login';
            return;
        }
        const tasks = await response.json();
        document.querySelectorAll('.task-list').forEach(list => list.innerHTML = '');
        tasks.forEach(task => renderTask(task));
    } catch (error) {
        console.error('Ошибка загрузки задач:', error);
    }
}

function renderTask(task) {
    const card = document.createElement('div');
    card.className = 'task-card';
    card.draggable = true;
    card.dataset.id = task.id;
    card.dataset.status = task.status;
    card.textContent = task.title;

    card.addEventListener('dragstart', (e) => {
        e.dataTransfer.setData('text/plain', task.id);
        card.classList.add('dragging');
    });

    card.addEventListener('dragend', () => card.classList.remove('dragging'));

    const column = document.querySelector(`#col-${task.status} .task-list`);
    if (column) column.appendChild(card);
}

function setupDragAndDrop() {
    const columns = document.querySelectorAll('.column');

    columns.forEach(column => {
        column.addEventListener('dragover', (e) => {
            e.preventDefault();
            column.style.backgroundColor = '#dbe0e8';
        });

        column.addEventListener('dragleave', () => {
            column.style.backgroundColor = '';
        });

        column.addEventListener('drop', async (e) => {
            e.preventDefault();
            column.style.backgroundColor = '';

            const taskId = e.dataTransfer.getData('text/plain');
            const newStatus = column.dataset.status;
            const card = document.querySelector(`.task-card[data-id="${taskId}"]`);
            if (!card) return;

            const oldStatus = card.dataset.status;
            const oldList = card.parentElement;
            if (oldStatus === newStatus) return;

            column.querySelector('.task-list').appendChild(card);
            card.dataset.status = newStatus;

            try {
                const response = await fetch(`${API}/tasks/${taskId}`, {
                    method: 'PUT',
                    headers: authHeaders(),
                    body: JSON.stringify({ status: newStatus })
                });
                if (!response.ok) throw new Error('Ошибка сервера');
            } catch (error) {
                console.error('Не удалось сохранить статус:', error);
                oldList.appendChild(card);
                card.dataset.status = oldStatus;
                alert('Не удалось сохранить изменения.');
            }
        });
    });
}

function setupButtons() {
    document.getElementById('add-task-btn')?.addEventListener('click', async () => {
        const title = prompt('Введите название задачи:');
        if (!title) return;
        const res = await fetch(`${API}/tasks`, {
            method: 'POST',
            headers: authHeaders(),
            body: JSON.stringify({ title })
        });
        if (res.ok) {
            loadTasks();
        } else {
            alert('Не удалось создать задачу');
        }
    });

    document.getElementById('ai-btn')?.addEventListener('click', async () => {
        const modal = document.getElementById('ai-modal');
        const text = document.getElementById('ai-text');
        text.textContent = 'Анализирую задачи...';
        modal.classList.remove('hidden');
        try {
            const res = await fetch(`${API}/ai/advice`, { headers: authHeaders() });
            const data = await res.json();
            text.textContent = data.advice || 'Нет ответа';
        } catch (e) {
            text.textContent = 'Ошибка получения совета';
        }
    });
}

function setupModalClose() {
    const modal = document.getElementById('ai-modal');
    const closeBtn = document.getElementById('close-modal');

    closeBtn?.addEventListener('click', () => {
        modal.classList.add('hidden');
    });

    modal?.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.add('hidden');
        }
    });
}