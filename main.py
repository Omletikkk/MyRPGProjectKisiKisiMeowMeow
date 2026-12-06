from fastapi import FastAPI
from database import Session, User, Artifact
from routers import auth, shop, locations, battle, chat, tavern, inventory, endless
from sqlalchemy import func

app = FastAPI()

# Главный файл. Запускает fast api, запускает наши роутеры, а также содержит эндпоинты
# для лидербордов

app.include_router(auth.router)
app.include_router(shop.router)
app.include_router(locations.router)
app.include_router(battle.router)
app.include_router(chat.router)
app.include_router(tavern.router)
app.include_router(inventory.router)
app.include_router(endless.router)

@app.get("/leaderboard/rich")
def leaderboard_rich():
    db = Session()
    try:
        top = db.query(User).order_by(User.gold.desc()).limit(5).all()
        return {"leaders": [{"name": u.name, "val": u.gold, "char_class": u.char_class, "level": u.level} for u in top]}
    finally:
        db.close()

@app.get("/leaderboard/killers")
def leaderboard_killers():
    db = Session()
    try:
        top = db.query(User).order_by(User.kills.desc()).limit(5).all()
        return {"leaders": [{"name": u.name, "val": u.kills, "char_class": u.char_class, "level": u.level} for u in top]}
    finally:
        db.close()

@app.get("/leaderboard/collectors")
def leaderboard_collectors():
    db = Session()
    try:
        top = db.query(User.name, User.char_class, User.level, func.count(Artifact.id).label("art_count")) \
                .join(Artifact, User.id == Artifact.user_id) \
                .group_by(User.id) \
                .order_by(func.count(Artifact.id).desc()) \
                .limit(5).all()
        return {"leaders": [{"name": t[0], "val": t[3], "char_class": t[1], "level": t[2]} for t in top]}
    finally:
        db.close()

@app.get("/leaderboard/endless")
def leaderboard_endless():
    db = Session()
    try:
        top = db.query(User).order_by(User.endless_record.desc()).limit(5).all()
        return {"leaders": [{"name": u.name, "val": u.endless_record, "char_class": u.char_class, "level": u.level} for u in top]}
    finally:
        db.close()