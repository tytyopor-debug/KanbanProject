from models import db, Task

def get_by_user(user_id: int):
    return Task.query.filter_by(user_id=user_id).all()

def get_by_status(user_id: int, status: str):
    return Task.query.filter_by(user_id=user_id, status=status).all()

def update_status(task_id: int, status: str):
    task = Task.query.get(task_id)
    if task:
        task.status = status
        db.session.commit()
    return task

def create_task(user_id: int, title: str):
    task = Task(title=title, user_id=user_id, status='todo')
    db.session.add(task)
    db.session.commit()
    return task