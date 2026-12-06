from fastapi import APIRouter, HTTPException, Header
from database import Session, Battle, Artifact
from security import get_user_by_token
from game_logic import calculate_stats, generate_endless_enemy, generate_final_boss, generate_god_boss

router = APIRouter()


# По-факту, единственное интересное решение, которое я хотел реализовать для того, чтобы выполнить
# условия ТЗ. Решил реализовать эндлесс для того, чтобы нормально было чото делать в эндгейме.
# так что, было интересно. Плюсом, я подумывал реализовать все в геймлоджик, но понял, что это идея не очень

@router.post("/endless/start")
def start_endless(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        user.endless_wave = 1
        enemy = generate_endless_enemy(1)
        db.query(Battle).filter(Battle.user_id == user.id).delete()
        db.add(Battle(user_id=user.id, enemy_name=enemy["name"], enemy_hp=enemy["hp"], enemy_max_hp=enemy["hp"],
                      enemy_defense=enemy["def"], enemy_damage=enemy["dmg"]))
        db.commit()
        return {"message": "Вы вошли в Бесконечное Подземелье! Волна 1.", "wave": 1}
    finally:
        db.close()


@router.post("/endless/next_wave")
def next_wave(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl,
                                arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        user.hp = min(stats["max_hp"], user.hp + int(stats["max_hp"] * 0.2))
        user.mana = min(stats["max_mana"], user.mana + int(stats["max_mana"] * 0.2))
        user.endless_wave += 1
        new_wave = user.endless_wave
        db.query(Battle).filter(Battle.user_id == user.id).delete()

        if new_wave == 25:
            boss = generate_final_boss()
            db.add(Battle(user_id=user.id, enemy_name=boss["name"], enemy_hp=boss["hp"], enemy_max_hp=boss["hp"],
                          enemy_defense=boss["def"], enemy_damage=0))
            db.commit()
            return {"message": "⚠️ ВНИМАНИЕ! На 25-й волне вас ждет ТЕМНАЯ ТЕНЬ!", "wave": 25, "boss": True,
                    "text": "Вы можете принять вызов или отказаться."}
        elif new_wave == 50:
            boss = generate_god_boss()
            db.add(Battle(user_id=user.id, enemy_name=boss["name"], enemy_hp=boss["hp"], enemy_max_hp=boss["hp"],
                          enemy_defense=boss["def"], enemy_damage=boss["dmg"]))
            db.commit()
            return {"message": "🌟 НЕБОЖИТЕЛЬ! Создание из иного мира!", "wave": 50, "boss": True,
                    "text": "Если вы победите, то получите Оружие Бога!"}
        else:
            enemy = generate_endless_enemy(new_wave)
            db.add(Battle(user_id=user.id, enemy_name=enemy["name"], enemy_hp=enemy["hp"], enemy_max_hp=enemy["hp"],
                          enemy_defense=enemy["def"], enemy_damage=enemy["dmg"]))
            db.commit()
            return {"message": f"Волна {new_wave} начинается!", "wave": new_wave, "boss": False}
    finally:
        db.close()


@router.post("/endless/flee_boss")
def flee_boss(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        db.query(Battle).filter(Battle.user_id == user.id).delete()
        user.location = "Деревня"
        user.endless_wave = 0
        db.commit()
        return {"message": "Вы отказались от дуэли. Возвращайтесь, когда станете сильнее."}
    finally:
        db.close()


@router.post("/endless/set_record")
def set_record(wave: int, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if wave > user.endless_record: user.endless_record = wave
        user.endless_wave = 0
        db.commit()
        return {"message": "Рекорд обновлен!"}
    finally:
        db.close()