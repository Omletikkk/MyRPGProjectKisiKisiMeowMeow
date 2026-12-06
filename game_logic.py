import json
import random
from database import Achievement


# тут по-факту, вся логика, тут добавить нечего,
# он хранит в себе все, что связано со статами, ачивками,
# и боссами (фиксированными), а также генерация артов

def calculate_stats(level, char_class, kills, weapon_lvl=0, armor_lvl=0, ring_lvl=0, artifacts=None, talent_war=0,
                    talent_def=0, rebirths=0, has_god_weapon=0):
    stats = {
        "max_hp": 100 + (level - 1) * 20,
        "attack": 10,
        "defense": (level - 1),
        "max_mana": 50
    }

    if char_class == "Маг":
        stats["max_mana"] += (level - 1) * 10
        stats["attack"] += (level - 1)
        stats["max_hp"] -= 20
        if stats["max_hp"] < 10: stats["max_hp"] = 10
    elif char_class == "Мечник":
        stats["attack"] += (level - 1) * 3
        stats["max_hp"] += 30
        stats["defense"] += 2
        stats["max_mana"] += (level - 1) * 4

    if weapon_lvl > 0:
        if char_class == "Маг":
            stats["max_mana"] += weapon_lvl * 20
            stats["attack"] += weapon_lvl * 2
        else:
            stats["attack"] += weapon_lvl * 4

    if armor_lvl > 0:
        stats["max_hp"] += armor_lvl * 20
        stats["defense"] += armor_lvl * 2

    if ring_lvl > 0:
        stats["attack"] += ring_lvl * 2
        stats["max_mana"] += ring_lvl * 10
        stats["max_hp"] += ring_lvl * 10

    if artifacts:
        for art in artifacts:
            if art.is_equipped:
                a_stats = json.loads(art.stats_json)
                stats["attack"] += a_stats.get("attack", 0)
                stats["defense"] += a_stats.get("defense", 0)
                stats["max_hp"] += a_stats.get("max_hp", 0)
                stats["max_mana"] += a_stats.get("max_mana", 0)

    stats["attack"] += talent_war * 2
    stats["max_hp"] += talent_def * 20
    stats["defense"] += talent_def * 1

    if has_god_weapon:
        stats["attack"] += 500
        stats["max_hp"] += 2000
        stats["max_mana"] += 500
        stats["defense"] += 100

    rebirth_bonus = 1 + (rebirths * 0.10)
    stats["attack"] = int(stats["attack"] * rebirth_bonus)
    stats["max_hp"] = int(stats["max_hp"] * rebirth_bonus)
    stats["max_mana"] = int(stats["max_mana"] * rebirth_bonus)

    return stats


def give_achievement(db, user, ach_name, ach_desc):
    exists = db.query(Achievement).filter(
        Achievement.user_id == user.id,
        Achievement.ach_name == ach_name
    ).first()
    if not exists:
        new_ach = Achievement(user_id=user.id, ach_name=ach_name, ach_desc=ach_desc)
        db.add(new_ach)
        return f"\n🏆 Получено достижение: {ach_name} ({ach_desc})!"
    return ""


def generate_random_artifact(player_level=1):
    names = ["Кольцо Бездны", "Амулет Вампира", "Проклятый череп", "Сфера Хаоса", "Клык Дракона", "Око Титана"]
    name = random.choice(names)
    base_plus = 5 + (player_level * 2)
    base_minus = 3 + (player_level * 1)
    plus_stat = random.choice(["attack", "defense", "max_hp", "max_mana"])
    minus_stat = random.choice(["attack", "defense", "max_hp", "max_mana"])
    while minus_stat == plus_stat:
        minus_stat = random.choice(["attack", "defense", "max_hp", "max_mana"])
    plus_val = random.randint(base_plus, int(base_plus * 1.5))
    minus_val = random.randint(base_minus, int(base_minus * 1.2))
    stats = {plus_stat: plus_val, minus_stat: -minus_val}
    return name, json.dumps(stats)


def generate_endless_enemy(wave: int):
    hp = 30 + (wave * 40)
    defense = wave * 3
    damage = 20 + (wave * 10)
    return {"name": f"Монстр {wave} волны", "hp": hp, "def": defense, "dmg": damage}


def generate_final_boss():
    return {"name": "Темная Тень", "hp": 2000, "def": 30, "dmg": 0}


def generate_god_boss():
    return {"name": "Небожитель", "hp": 10000, "def": 100, "dmg": 500}