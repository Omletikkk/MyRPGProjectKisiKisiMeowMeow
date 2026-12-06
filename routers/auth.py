from fastapi import APIRouter, HTTPException, Header
import random
from database import Session, User, Achievement, Artifact, Battle
from security import hash_password, create_token, get_user_by_token
from game_logic import calculate_stats, give_achievement

router = APIRouter()

# Отвечает за вход, регистрацию, выдачу токена сессии,
# просмотр статов, прокачку талантов, перерождение и админ-команды. Все жестко захардкожено

@router.post("/login")
def login(name: str, password: str):
    db = Session()
    try:
        user = db.query(User).filter(User.name == name).first()
        if not user or user.password_hash != hash_password(password):
            raise HTTPException(401, "Неверный логин или пароль")
        token = create_token(db, user.id)
        db.commit()
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths)
        if user.hp > stats["max_hp"]: user.hp = stats["max_hp"]
        if user.mana > stats["max_mana"]: user.mana = stats["max_mana"]
        db.commit()
        return {"token": token, "name": user.name, "hp": user.hp, "mana": user.mana, "gold": user.gold, "exp": user.exp, "level": user.level, "location": user.location}
    finally:
        db.close()

@router.post("/register")
def register(name: str, password: str):
    db = Session()
    try:
        if db.query(User).filter(User.name == name).first():
            raise HTTPException(400, "Имя занято")
        char_class = random.choice(["Маг", "Мечник"])
        db.add(User(name=name, password_hash=hash_password(password), char_class=char_class))
        db.commit()
        return {"message": f"Вы зарегистрированы как {char_class}!"}
    finally:
        db.close()

@router.get("/stats")
def get_stats(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        if user.hp > stats["max_hp"]:
            user.hp = stats["max_hp"]
            db.commit()
        if user.mana > stats["max_mana"]:
            user.mana = stats["max_mana"]
            db.commit()
        achs = db.query(Achievement).filter(Achievement.user_id == user.id).all()
        ach_list = [{"name": a.ach_name, "desc": a.ach_desc} for a in achs]
        return {
            "name": user.name, "char_class": user.char_class, "level": user.level, "hp": user.hp,
            "mana": user.mana, "gold": user.gold, "max_hp": stats["max_hp"], "attack": stats["attack"],
            "defense": stats["defense"], "max_mana": stats["max_mana"], "potions_hp": user.potions_hp,
            "potions_mp": user.potions_mp, "kills": user.kills, "achievements": ach_list,
            "weapon_lvl": user.weapon_lvl, "armor_lvl": user.armor_lvl, "ring_lvl": user.ring_lvl,
            "skill1_cd": user.skill1_cd, "skill2_cd": user.skill2_cd,
            "talent_points": user.talent_points, "talent_war": user.talent_war, "talent_def": user.talent_def, "rebirths": user.rebirths,
            "has_god_weapon": user.has_god_weapon
        }
    finally:
        db.close()

@router.post("/level_up_talent")
def level_up_talent(talent_type: str, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.talent_points < 1: raise HTTPException(400, "Нет очков талантов")
        if talent_type == "war": user.talent_war += 1
        elif talent_type == "def": user.talent_def += 1
        else: raise HTTPException(400, "Неизвестный талант")
        user.talent_points -= 1
        db.commit()
        return {"message": "Талант улучшен!"}
    finally:
        db.close()

@router.post("/rebirth")
def rebirth(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.level < 50: raise HTTPException(400, "Для перерождения нужен 50 уровень!")
        user.level = 1
        user.exp = 0
        user.hp = 100
        user.mana = 50
        user.talent_points = 0
        user.talent_war = 0
        user.talent_def = 0
        user.rebirths += 1
        user.location = "Деревня"
        db.query(Battle).filter(Battle.user_id == user.id).delete()
        ach_text = give_achievement(db, user, "Бессмертный", "Совершить перерождение")
        db.commit()
        return {"message": f"Вы прошли игру на одну из концовок... Такие дела.{ach_text}", "rebirths": user.rebirths}
    finally:
        db.close()

@router.post("/admin")
def admin_panel(code: str, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if code == "123456789":
            user.level = 100
            user.gold = 999999
            user.talent_points += 50
            db.commit()
            return {"message": "ЧИТ-КОД АКТИВИРОВАН! Уровень 100, золото 999999, +50 очков талантов."}
        else:
            raise HTTPException(400, "Неверный код")
    finally:
        db.close()