document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
    setupDragAndDrop();
});

// Загрузка задач с сервера
async function loadTasks() {
    try {
        const response = await fetch('/api/tasks');
        const tasks = await response.json();
        
        // Очищаем колонки перед отрисовкой
        document.querySelectorAll('.task-list').forEach(list => list.innerHTML = '');

        tasks.forEach(task => {
            renderTask(task);
        });
    } catch (error) {
        console.error('Ошибка загрузки задач:', error);
    }
}

// Создание HTML-карточки задачи
function renderTask(task) {
    const card = document.createElement('div');
    card.className = 'task-card';
    card.draggable = true;
    card.dataset.id = task.id;
    card.dataset.status = task.status;
    card.textContent = task.title;

    // Обработчики для Drag-and-Drop
    card.addEventListener('dragstart', (e) => {
        e.dataTransfer.setData('text/plain', task.id);
        card.classList.add('dragging');
    });

    card.addEventListener('dragend', () => {
        card.classList.remove('dragging');
    });

    // Находим нужную колонку и добавляем карточку
    const column = document.querySelector(`#col-${task.status} .task-list`);
    if (column) {
        column.appendChild(card);
    }
}

// Настройка зон для сброса (колонок)
function setupDragAndDrop() {
    const columns = document.querySelectorAll('.column');

    columns.forEach(column => {
        column.addEventListener('dragover', (e) => {
            e.preventDefault(); // Разрешаем сброс
            column.style.backgroundColor = '#dbe0e8'; // Подсветка при наведении
        });

        column.addEventListener('dragleave', () => {
            column.style.backgroundColor = ''; // Убираем подсветку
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

            // Если перетащили в ту же колонку — ничего не делаем
            if (oldStatus === newStatus) return;

            // Визуально переносим карточку
            column.querySelector('.task-list').appendChild(card);
            card.dataset.status = newStatus;

            // Отправляем запрос на сервер
            try {
                const response = await fetch(`/api/tasks/${taskId}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ status: newStatus })
                });

                if (!response.ok) throw new Error('Ошибка сервера');
            } catch (error) {
                console.error('Не удалось сохранить статус:', error);
                // Откат (возвращаем карточку на место)
                oldList.appendChild(card);
                card.dataset.status = oldStatus;
                alert('Не удалось сохранить изменения. Проверьте сервер.');
            }
        });
    });
}