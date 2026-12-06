from fastapi import APIRouter, HTTPException, Header
import random
from database import Session, Artifact
from security import get_user_by_token
from game_logic import calculate_stats

router = APIRouter()

# Таверна. Игрок может отдохнуть за 5 золота (восстанавливает ХП и ману),
# взять контракт на убийство 5 мобов и сдать его, чтобы получить награду.

@router.post("/tavern/rest")
def tavern_rest(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.location != "Деревня": raise HTTPException(400, "Таверна есть только в деревне")
        if user.gold < 5: raise HTTPException(400, "Недостаточно золота (нужно 5)")
        user.gold -= 5
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        user.hp = stats["max_hp"]
        user.mana = stats["max_mana"]
        db.commit()
        return {"message": "Вы отдохнули в таверне и восстановили силы."}
    finally:
        db.close()

@router.post("/tavern/quest")
def tavern_quest(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.location != "Деревня": raise HTTPException(400, "Таверна есть только в деревне")
        if user.quest_active == 1: raise HTTPException(400, "У вас уже есть активный квест")
        user.quest_active = 1
        user.quest_kills = 0
        db.commit()
        return {"message": "Вы взяли контракт: 'Убить 5 монстров в любой зоне'."}
    finally:
        db.close()

@router.get("/tavern/quest_status")
def quest_status(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.quest_active == 0: return {"active": False, "text": "Нет активных квестов."}
        if user.quest_kills >= 5: return {"active": True, "text": "Квест выполнен! Поговорите с трактирщиком за наградой."}
        return {"active": True, "text": f"Убито монстров: {user.quest_kills} / 5."}
    finally:
        db.close()

@router.post("/tavern/claim")
def claim_quest(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        if user.quest_active == 0 or user.quest_kills < 5: raise HTTPException(400, "Вы еще не выполнили квест")
        user.gold += 100
        user.potions_hp += 1
        user.quest_active = 0
        user.quest_kills = 0
        db.commit()
        return {"message": "Квест сдан! Вы получили 100 золота и зелье здоровья."}
    finally:
        db.close()