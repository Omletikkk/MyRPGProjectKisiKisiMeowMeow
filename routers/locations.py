from fastapi import APIRouter, HTTPException, Header
import random
from database import Session, Battle
from security import get_user_by_token
from game_logic import calculate_stats

router = APIRouter()

# Локации в мире.
# Проверка уровней
# Мобы захардкожены, так что можно нерфить / баффать

@router.post("/action")
def action(action_type: str, zone: str = "", token: str = Header(None)):
    db = Session()
    user, user_id = get_user_by_token(db, token)
    if not user:
        db.close();
        raise HTTPException(401, "Неверный токен юзера")

    if db.query(Battle).filter(Battle.user_id == user_id).first():
        db.close();
        raise HTTPException(400, "Вы находитесь в драке!!!!!!!")

    text = ""

    if action_type == "go_forest":
        user.location = zone

        if zone == "Лес (фармилка для керри)":
            enemies = [{"name": "Слайм", "hp": 30, "def": 0, "dmg": 5},
                       {"name": "Гоблин", "hp": 40, "def": 1, "dmg": 10}]
        elif zone == "Пещера":
            if user.level < 5: db.close(); raise HTTPException(400, "Для Пещеры нужен 5 уровень")
            enemies = [{"name": "Крутой скелет", "hp": 80, "def": 3, "dmg": 25},
                       {"name": "Тролль", "hp": 120, "def": 6, "dmg": 40}]
        elif zone == "Руины (тиммейты)":
            if user.level < 10: db.close(); raise HTTPException(400, "Для Руин нужен 10 уровень")
            enemies = [{"name": "Призрак", "hp": 150, "def": 8, "dmg": 60},
                       {"name": "Голем", "hp": 200, "def": 12, "dmg": 90}]
        elif zone == "Болото":
            if user.level < 20: db.close(); raise HTTPException(400, "Для Болота нужен 20 уровень")
            enemies = [{"name": "Болотная тварь", "hp": 350, "def": 15, "dmg": 150},
                       {"name": "Ядовитая гидра", "hp": 450, "def": 18, "dmg": 200}]
        elif zone == "Вулкан":
            if user.level < 30: db.close(); raise HTTPException(400, "Для Вулкана нужен 30 уровень")
            enemies = [{"name": "Огненный элементаль", "hp": 600, "def": 22, "dmg": 350},
                       {"name": "Лавовый дракон", "hp": 800, "def": 25, "dmg": 450}]
        elif zone == "Ледяная Бездна":
            if user.level < 40: db.close(); raise HTTPException(400, "Для Ледяной Бездны нужен 40 уровень")
            enemies = [{"name": "Морозный лич", "hp": 1000, "def": 30, "dmg": 600},
                       {"name": "Ледяной титан", "hp": 1300, "def": 35, "dmg": 800},
                       {"name": "Артес", "hp": 6767, "def": 35, "dmg": 800}]
        elif zone == "Забытый Город":
            if user.level < 50: db.close(); raise HTTPException(400, "Для Города нужен 50 уровень")
            enemies = [{"name": "Древний страж", "hp": 1800, "def": 40, "dmg": 1200},
                       {"name": "Безликий бог", "hp": 2200, "def": 45, "dmg": 1500},
                       {"name": "СТАРЫЙ БОГ", "hp": 148867, "def": 67, "dmg": 1800}]

        else:
            db.close();
            raise HTTPException(400, "Неизвестная зона")

        enemy = random.choice(enemies)
        db.add(Battle(
            user_id=user.id, enemy_name=enemy["name"], enemy_hp=enemy["hp"],
            enemy_max_hp=enemy["hp"], enemy_defense=enemy["def"], enemy_damage=enemy["dmg"]
        ))
        db.commit()
        text = f"Вы вошли в {zone}. На вас напал {enemy['name']}!"

    elif action_type == "go_village":
        user.location = "Деревня"
        text = "Вы вернулись ДОМООЙЙЙ"

    db.commit()
    response = {
        "text": text, "hp": user.hp, "mana": user.mana, "gold": user.gold,
        "exp": user.exp, "level": user.level, "location": user.location
    }
    db.close()
    return response