import os
import sys
import threading
import time
import logging
import webbrowser

from flask import Flask, render_template, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash

from models import db
from repositories import user_repo, task_repo

# --- Пути для PyInstaller ---
def resource_path(rel):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)

# База данных рядом с .exe (или рядом с app.py в режиме разработки)
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, 'app.db')

app = Flask(
    __name__,
    template_folder=resource_path('templates'),
    static_folder=resource_path('static')
)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key-change-in-production'

db.init_app(app)
jwt = JWTManager(app)

# --- Логирование ---
logging.basicConfig(
    filename=os.path.join(BASE_DIR, 'app.log'),
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)

# --- Фоновая задача (уведомление) ---
def send_notification(user_id, task_title, status):
    time.sleep(2)
    msg = f'[BG] Notification sent: user={user_id}, task="{task_title}" -> {status}'
    print(msg)
    logging.info(msg)

# --- Страницы (HTML) ---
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

# --- API ---
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    if user_repo.get_by_username(data['username']):
        return jsonify({"error": "Пользователь уже существует"}), 400
    hashed = generate_password_hash(data['password'])
    user_repo.create_user(data['username'], hashed)
    return jsonify({"success": True}), 201

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    user = user_repo.get_by_username(data['username'])
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({"error": "Неверный логин или пароль"}), 401
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": access_token}), 200

@app.route('/api/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    user_id = int(get_jwt_identity())
    tasks = task_repo.get_by_user(user_id)
    return jsonify([{"id": t.id, "title": t.title, "status": t.status} for t in tasks])

@app.route('/api/tasks', methods=['POST'])
@jwt_required()
def create_task():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    task = task_repo.create_task(user_id, data['title'])
    threading.Thread(
        target=send_notification,
        args=(user_id, task.title, task.status),
        daemon=True
    ).start()
    return jsonify({"id": task.id, "title": task.title, "status": task.status}), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    data = request.get_json()
    task = task_repo.update_status(task_id, data['status'])
    if not task:
        return jsonify({"error": "Задача не найдена"}), 404
    threading.Thread(
        target=send_notification,
        args=(int(get_jwt_identity()), task.title, task.status),
        daemon=True
    ).start()
    return jsonify({"success": True, "id": task.id, "status": task.status})

# --- ИИ-ассистент ---
@app.route('/api/ai/advice', methods=['GET'])
@jwt_required()
def ai_advice():
    user_id = int(get_jwt_identity())
    tasks = task_repo.get_by_status(user_id, 'in_progress')
    if not tasks:
        return jsonify({"advice": "Нет задач в работе — нечего анализировать."})
    titles = [t.title for t in tasks]
    advice = analyze_with_llm(titles)
    return jsonify({"advice": advice})

def analyze_with_llm(titles):
    lines = '\n'.join(f'- {t}' for t in titles)
    return (
        f"Анализ приоритетов для задач в работе:\n{lines}\n\n"
        "Рекомендация: сначала завершите задачу с наибольшим количеством зависимостей. "
        "Затем переходите к задачам с коротким сроком. "
        "(Это демо-ответ; для реального LLM подключите OpenAI API в функции analyze_with_llm.)"
    )

# Создание таблиц при первом запуске
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    # Автозапуск браузера через 1.5 секунды
    threading.Timer(1.5, lambda: webbrowser.open('http://127.0.0.1:5000')).start()
    app.run(debug=False, host='127.0.0.1', port=5000)