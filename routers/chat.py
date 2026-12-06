from fastapi import APIRouter, HTTPException, Header
from database import Session, ChatMessage
from security import get_user_by_token

router = APIRouter()

# просто чат, клиент отправляет post запрос через текст и токен, который выдается по деффолту
# ищет по токену юзера в бд, если нет - ошибка 401.

@router.post("/chat/send")
def send_message(text: str, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if not text.strip(): raise HTTPException(400, "Пустое сообщение")
        text = text[:100]
        db.add(ChatMessage(user_name=user.name, text=text))
        db.commit()
        return {"message": "Отправлено"}
    finally:
        db.close()

@router.get("/chat/messages")
def get_messages():
    db = Session()
    try:
        msgs = db.query(ChatMessage).order_by(ChatMessage.id.desc()).limit(20).all()
        msgs.reverse()
        return {"messages": [{"user": m.user_name, "text": m.text, "time": m.created_at} for m in msgs]}
    finally:
        db.close()