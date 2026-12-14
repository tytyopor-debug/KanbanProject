from models import db, User

def get_by_username(username: str):
    return User.query.filter_by(username=username).first()

def create_user(username: str, password_hash: str, role: str = 'user'):
    user = User(username=username, password_hash=password_hash, role=role)
    db.session.add(user)
    db.session.commit()
    return user