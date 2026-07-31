from models import db
from models.user import User

def register_user(username, email, password, role='staff'):
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return None, "Username or Email already exists."
    
    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user, None

def authenticate_user(username_or_email, password):
    user = User.query.filter(
        (User.username == username_or_email) | (User.email == username_or_email)
    ).first()
    
    if user and user.check_password(password):
        return user
    return None
