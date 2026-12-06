from fastapi import APIRouter, HTTPException, Header
import random
from database import Session, Battle, Artifact
from security import get_user_by_token
from game_logic import calculate_stats, give_achievement, generate_random_artifact

router = APIRouter()


# обычная битва, считает урон, применяет скиллы, обработка смертей
# выдача лута и сундуки. Все находится здесь

def player_attack(player, battle, stats, attack_type):
    text = ""
    is_stunned = 0
    enemy_damage = 0
    reflect_damage = 0
    is_boss = "Тень" in battle.enemy_name or "Небожитель" in battle.enemy_name
    base_enemy_dmg = 10
    if "|" in battle.enemy_name:
        try:
            base_enemy_dmg = int(battle.enemy_name.split("|")[1])
        except:
            pass
    else:
        base_enemy_dmg = battle.enemy_damage

    if attack_type == "normal":
        damage = max(1, stats["attack"] - battle.enemy_defense)
        battle.enemy_hp -= damage
        text = f"Обычный удар: {damage} урона. "
    elif attack_type == "heavy" and player.mana >= 20 and player.char_class == "Мечник":
        player.mana -= 20
        damage = max(1, int(stats["attack"] * 1.5) - battle.enemy_defense)
        battle.enemy_hp -= damage
        is_stunned = 1
        text = f"Тяжелый удар: {damage} урона (20 маны). Враг оглушен. "
    elif attack_type == "fireball" and player.mana >= 15 and player.char_class == "Маг":
        player.mana -= 15
        damage = int(stats["attack"] + player.mana * 0.5)
        battle.enemy_hp -= damage
        text = f"Фаербол: {damage} урона (15 маны). "
    elif attack_type == "skill1":
        if player.char_class == "Мечник" and player.level >= 5 and player.mana >= 40 and player.skill1_cd == 0:
            player.mana -= 40
            player.skill1_cd = 3
            damage = max(1, int(stats["attack"] * 2.5) - battle.enemy_defense)
            battle.enemy_hp -= damage
            is_stunned = 2
            text = f"💥 УДАР ПО ЯЙЦАМ! {damage} урона! (оглушен на 2 хода). "
        elif player.char_class == "Маг" and player.level >= 5 and player.mana >= 50 and player.skill1_cd == 0:
            player.mana -= 50
            player.skill1_cd = 3
            damage = int(stats["attack"] + player.mana * 0.8)
            battle.enemy_hp -= damage
            text = f"🍺 ОГРОМНЫЙ ПИВНОЙ ШАРИК! {damage} урона. "
        else:
            return "Навык недоступен или на перезарядке!", 0, 0, 0
    elif attack_type == "skill2":
        if player.char_class == "Мечник" and player.level >= 10 and player.mana >= 60 and player.skill2_cd == 0:
            player.mana -= 60
            player.skill2_cd = 4
            damage = max(1, int(stats["attack"] * 3) - battle.enemy_defense)
            battle.enemy_hp -= damage
            text = f"🌪️ ЯЙЦЕХВАТ! {damage} урона! "
        elif player.char_class == "Маг" and player.level >= 10 and player.mana >= 80 and player.skill2_cd == 0:
            player.mana -= 80
            player.skill2_cd = 4
            damage = int(stats["attack"] + player.mana * 1.2)
            battle.enemy_hp -= damage
            text = f"☄️ СЫРНЫЙ ШАР! {damage} урона! "
        else:
            return "Навык недоступен или на перезарядке!", 0, 0, 0
    elif attack_type == "heal" and player.mana >= 20 and player.char_class == "Маг":
        player.mana -= 20
        player.hp = min(stats["max_hp"], player.hp + 30 + stats["attack"])
        text = "Лечение (20 маны). "
    elif attack_type == "parry" and player.mana >= 20:
        player.mana -= 20
        text = "Защита (20 маны). "

    if is_stunned == 0:
        if is_boss:
            if "Небожитель" in battle.enemy_name:
                enemy_damage = int(player.hp * 0.25)
            else:
                enemy_damage = int(player.hp * 0.10)
            text += f"\n\n🌑 {battle.enemy_name.split('|')[0]} концентрирует тьму!"
        else:
            enemy_damage = random.randint(base_enemy_dmg, base_enemy_dmg + 5)
        if attack_type == "parry" and not is_boss:
            reflect_damage = int(enemy_damage * 0.5)

    return text, is_stunned, enemy_damage, reflect_damage


@router.get("/battle/state")
def battle_state(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        battle = db.query(Battle).filter(Battle.user_id == user_id).first()
        if not battle: raise HTTPException(404, "Бой не найден")
        name = battle.enemy_name.split("|")[0]
        return {"enemy_name": name, "enemy_hp": battle.enemy_hp, "enemy_max_hp": battle.enemy_max_hp,
                "player_hp": user.hp}
    finally:
        db.close()


@router.post("/battle/attack")
def battle_attack(attack_type: str, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        battle = db.query(Battle).filter(Battle.user_id == user_id).first()
        if not battle: raise HTTPException(404, "Бой не найден")

        if user.skill1_cd > 0: user.skill1_cd -= 1
        if user.skill2_cd > 0: user.skill2_cd -= 1

        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl,
                                arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)

        if attack_type == "heavy" and user.mana < 20: return {"text": "Недостаточно маны", "battle_over": False}
        if attack_type == "skill1" and user.mana < (40 if user.char_class == "Мечник" else 50): return {
            "text": "Недостаточно маны для навыка", "battle_over": False}
        if attack_type == "skill2" and user.mana < (60 if user.char_class == "Мечник" else 80): return {
            "text": "Недостаточно маны для навыка", "battle_over": False}

        text, is_stunned, enemy_damage, reflect_damage = player_attack(user, battle, stats, attack_type)
        if text.startswith("Навык недоступен"): return {"text": text, "battle_over": False}

        if battle.enemy_hp > 0:
            if is_stunned > 0:
                text += f"\n{battle.enemy_name.split('|')[0]} оглушен ({is_stunned} х.) и пропускает ход."
            elif enemy_damage > 0:
                is_boss = "Тень" in battle.enemy_name or "Небожитель" in battle.enemy_name
                if attack_type == "parry" and not is_boss:
                    battle.enemy_hp -= reflect_damage
                    text += f"\nПарировано! Враг получил {reflect_damage} урона."
                else:
                    if is_boss:
                        user.hp -= enemy_damage
                        text += f"\n🌑 {battle.enemy_name.split('|')[0]} нанес {enemy_damage} чистого урона (сквозь защиту)!"
                    else:
                        actual_damage = max(1, enemy_damage - stats["defense"])
                        user.hp -= actual_damage
                        text += f"\n{battle.enemy_name.split('|')[0]} нанес {actual_damage} урона."

        if battle.enemy_hp <= 0:
            gold_reward, exp_reward = 20, 50
            if "Монстр" in battle.enemy_name:
                wave_num = int(battle.enemy_name.split()[1])
                gold_reward = 20 + (wave_num * 15)
                exp_reward = 50 + (wave_num * 25)
            elif user.location == "Пещера":
                gold_reward, exp_reward = 40, 100
            elif "Руины" in user.location:
                gold_reward, exp_reward = 80, 200
            elif user.location == "Болото":
                gold_reward, exp_reward = 150, 400
            elif user.location == "Вулкан":
                gold_reward, exp_reward = 250, 700
            elif user.location == "Ледяная Бездна":
                gold_reward, exp_reward = 400, 1200
            elif user.location == "Забытый Город":
                gold_reward, exp_reward = 600, 2000

            if "Небожитель" in battle.enemy_name:
                user.has_god_weapon = 1
                text += f"\n\n🌟 ВЫ ПОБЕДИЛИ НЕБОЖИТЕЛЯ! Вы получили ОРУЖИЕ БОГА! 🌟"
                text += give_achievement(db, user, "Убийца Богов", "Победить Небожителя")
                exp_reward, gold_reward = 50000, 10000
            elif "Тень" in battle.enemy_name:
                pass

            text += f"\n{battle.enemy_name.split('|')[0]} повержен! +{exp_reward} опыта, +{gold_reward} золота."
            user.gold += gold_reward
            user.exp += exp_reward
            user.kills += 1

            if user.quest_active == 1:
                user.quest_kills += 1
                if user.quest_kills == 5:
                    text += "\n📜 Контракт выполнен! Возвращайтесь в таверну за наградой."
                else:
                    text += f"\n📜 Прогресс контракта: {user.quest_kills}/5."

            if random.random() < 0.10:
                art_name, art_stats = generate_random_artifact(user.level)
                db.add(Artifact(user_id=user.id, name=art_name, stats_json=art_stats))
                text += f"\n✨ Вам выпал артефакт: {art_name}! (Проверьте инвентарь)"

            if user.kills == 5: text += give_achievement(db, user, "Начинающий охотник", "Убить 5 монстров")
            if user.kills == 20: text += give_achievement(db, user, "Гроза подземелий", "Убить 20 монстров")
            if user.kills == 50: text += give_achievement(db, user, "Легенда", "Убить 50 монстров")

            if user.exp >= user.level * 100:
                user.level += 1
                user.exp = 0
                user.talent_points += 1
                text += f"\n🎉 Уровень повышен! Теперь: {user.level} (Получено очко таланта)"
                if user.level == 5: text += give_achievement(db, user, "Ветеран", "Достичь 5 уровня")
                if user.level == 10: text += give_achievement(db, user, "Герой", "Достичь 10 уровня")

            db.delete(battle)
            db.commit()
            chest_found = random.random() < 0.33 and "Небожитель" not in battle.enemy_name
            return {"text": text, "battle_over": True, "player_win": True, "chest_found": chest_found}

        if user.hp <= 0:
            text += "\n💀 Вы погибли! Возврат в деревню."
            user.hp = stats["max_hp"] // 2
            user.location = "Деревня"
            if "Монстр" in battle.enemy_name or "Тень" in battle.enemy_name or "Небожитель" in battle.enemy_name:
                if user.endless_wave > user.endless_record: user.endless_record = user.endless_wave - 1
                user.endless_wave = 0
                text += f"\n🌑 Вы пали в Бесконечном Подземелье. Ваш рекорд: {user.endless_record} волн."
            db.delete(battle)
            db.commit()
            return {"text": text, "battle_over": True, "player_win": False, "chest_found": False}

        db.commit()
        return {"text": text, "battle_over": False}
    finally:
        db.close()


@router.post("/battle/chest")
def play_chest(guess: int, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        secret = random.randint(1, 3)
        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl,
                                arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)

        if guess == secret:
            user.gold += 60
            text = f"🎉 Вы угадали! Сундук открылся, внутри 60 золота."
            win = True
        else:
            damage = int(stats["max_hp"] * 0.33)
            user.hp -= damage
            if user.hp < 1: user.hp = 1
            text = f"💀 Вы не угадали (было {secret}). Из сундука вылетела ловушка! -{damage} HP."
            win = False
        db.commit()
        return {"text": text, "win": win}
    finally:
        db.close()


@router.post("/battle/use_potion")
def use_potion(potion_type: str, token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        battle = db.query(Battle).filter(Battle.user_id == user_id).first()
        if not battle: raise HTTPException(404, "Бой не найден")

        if user.skill1_cd > 0: user.skill1_cd -= 1
        if user.skill2_cd > 0: user.skill2_cd -= 1

        arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
        stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl, user.ring_lvl,
                                arts, user.talent_war, user.talent_def, user.rebirths, user.has_god_weapon)
        text = ""

        if potion_type == "hp":
            if user.potions_hp <= 0: return {"text": "Нет зелий здоровья", "battle_over": False}
            user.potions_hp -= 1
            user.hp = min(stats["max_hp"], user.hp + 50)
            text = "Выпили зелье здоровья (+50 HP). "
        elif potion_type == "mp":
            if user.potions_mp <= 0: return {"text": "Нет зелий маны", "battle_over": False}
            user.potions_mp -= 1
            user.mana = min(stats["max_mana"], user.mana + 30)
            text = "Выпили зелье маны (+30 MP). "

        base_enemy_dmg = battle.enemy_damage
        if "Тень" in battle.enemy_name or "Небожитель" in battle.enemy_name:
            enemy_damage = int(user.hp * 0.10) if "Тень" in battle.enemy_name else int(user.hp * 0.25)
            user.hp -= enemy_damage
            text += f"\n🌑 {battle.enemy_name.split('|')[0]} нанес {enemy_damage} чистого урона."
        else:
            enemy_damage = random.randint(base_enemy_dmg, base_enemy_dmg + 5)
            actual_damage = max(1, enemy_damage - stats["defense"])
            user.hp -= actual_damage
            text += f"\n{battle.enemy_name.split('|')[0]} нанес {actual_damage} урона."

        if user.hp <= 0:
            text += "\n💀 Вы погибли!"
            user.hp = stats["max_hp"] // 2
            user.location = "Деревня"
            db.delete(battle)
            db.commit()
            return {"text": text, "battle_over": True, "player_win": False}

        db.commit()
        return {"text": text, "battle_over": False}
    finally:
        db.close()


@router.post("/battle/flee")
def flee(token: str = Header(None)):
    db = Session()
    try:
        user, user_id = get_user_by_token(db, token)
        if not user: raise HTTPException(401, "Неверный токен")
        battle = db.query(Battle).filter(Battle.user_id == user_id).first()
        if not battle: raise HTTPException(404, "Бой не найден")

        if random.random() <= 0.25:
            db.delete(battle)
            db.commit()
            return {"text": "Вам удалось сбежать!", "battle_over": True}
        else:
            arts = db.query(Artifact).filter(Artifact.user_id == user.id).all()
            stats = calculate_stats(user.level, user.char_class, user.kills, user.weapon_lvl, user.armor_lvl,
                                    user.ring_lvl, arts, user.talent_war, user.talent_def, user.rebirths,
                                    user.has_god_weapon)
            damage = max(1, 15 - stats["defense"])
            user.hp -= damage
            text = f"Сбежать не удалось! -{damage} HP."

            if user.hp <= 0:
                user.hp = stats["max_hp"] // 2
                user.location = "Деревня"
                db.delete(battle)
                db.commit()
                return {"text": text + "\n💀 Вы погибли при побеге.", "battle_over": True, "player_win": False}

            db.commit()
            return {"text": text, "battle_over": False}
    finally:
        db.close()