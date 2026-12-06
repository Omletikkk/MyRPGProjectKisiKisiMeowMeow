from fastapi import APIRouter, HTTPException, Header
import json
from database import Session, Artifact
from security import get_user_by_token
from game_logic import calculate_stats

router = APIRouter()

# Инвентарь и артефакты. Тут мы достаем все амулеты игрока из БД,
# даем возможность надеть/снять их (влияет на статы) и разбить
# ненужные на золото (30 монет за штуку).

@router.get("/inventory")
def get_inventory(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        arts_list = [{"id": a.id, "name": a.name, "equipped": a.is_equipped, "stats": json.loads(a.stats_json)} for a in arts]
        return {"potions_hp": user.potions_hp, "potions_mp": user.potions_mp, "weapon_lvl": user.weapon_lvl, "armor_lvl": user.armor_lvl, "ring_lvl": user.ring_lvl, "artifacts": arts_list}
    finally:
        db.close()

@router.post("/inventory/toggle_artifact")
def toggle_artifact(art_id: int, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        art = db.query(Artifact).filter(Artifact.id == art_id, Artifact.user_id == user.id).first()
        if not art: raise HTTPException(404, "Артефакт не найден")
        art.is_equipped = not art.is_equipped
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        if user.hp > stats["max_hp"]: user.hp = stats["max_hp"]
        if user.mana > stats["max_mana"]: user.mana = stats["max_mana"]
        db.commit()
        status = "надет" if art.is_equipped else "снят"
        return {"message": f"Артефакт {art.name} {status}. (Статы пересчитаны)."}
    finally:
        db.close()

@router.post("/inventory/sell_artifact")
def sell_artifact(art_id: int, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        art = db.query(Artifact).filter(Artifact.id == art_id, Artifact.user_id == user.id).first()
        if not art: raise HTTPException(404, "Артефакт не найден")
        user.gold += 30
        db.delete(art)
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        if user.hp > stats["max_hp"]: user.hp = stats["max_hp"]
        if user.mana > stats["max_mana"]: user.mana = stats["max_mana"]
        db.commit()
        return {"message": f"Вы разбили {art.name} и получили 30 золота."}
    finally:
        db.close()