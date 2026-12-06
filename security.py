import hashlib
import uuid
from database import SessionModel

# тут немного помогла иишка, чтобы делать хэширование пароля и т.д,
# по-факту, защита маленькая.

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def create_token(db, user_id):
    token = str(uuid.uuid4())
    db.add(SessionModel(token=token, user_id=user_id))
    return token

def get_user_by_token(db, token):
    if not token:
        return None, None
    session = db.query(SessionModel).filter(SessionModel.token == token).first()
    if not session:
        return None, None
    return session.user, session.user_id