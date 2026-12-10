from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Временное хранилище задач (в памяти)
tasks_db = [
    {"id": 1, "title": "Сделать верстку", "status": "todo"},
    {"id": 2, "title": "Настроить JWT", "status": "in_progress"},
    {"id": 3, "title": "Написать тесты", "status": "done"}
]

@app.route('/')
@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

@app.route('/admin')
def admin_page():
    return render_template('admin.html')

# --- API для задач ---
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    return jsonify(tasks_db)

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    for task in tasks_db:
        if task['id'] == task_id:
            task['status'] = data.get('status', task['status'])
            return jsonify({"success": True, "task": task})
    return jsonify({"error": "Task not found"}), 404

if __name__ == '__main__':
    app.run(debug=True)