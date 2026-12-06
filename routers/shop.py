from fastapi import APIRouter, HTTPException, Header
from database import Session
from security import get_user_by_token
from game_logic import give_achievement

router = APIRouter()

# Магазин


PRICES = {"weapon": {1: 150, 2: 400, 3: 1000}, "armor": {1: 120, 2: 350, 3: 800}, "ring": {1: 100, 2: 300, 3: 700}}


@router.post("/buy")
def buy_item(item_type: str, token: str = Header(None), item_lvl: int = 0):
    db = Session()
    user, user_id = get_user_by_token(db, token)
    if not user: db.close(); raise HTTPException(401, "Неверный токен")
    if user.location != "Деревня": db.close(); raise HTTPException(400, "Покупки доступны только в деревне")

    message = ""
    if item_type == "potion_hp":
        if user.gold < 50: db.close(); raise HTTPException(400, "Недостаточно золота (нужно 50)")
        user.gold -= 50;
        user.potions_hp += 1;
        message = "Куплено зелье здоровья"
    elif item_type == "potion_mp":
        if user.gold < 40: db.close(); raise HTTPException(400, "Недостаточно золота (нужно 40)")
        user.gold -= 40;
        user.potions_mp += 1;
        message = "Куплено зелье маны"
    elif item_type == "yacht":
        if user.has_yacht: db.close(); raise HTTPException(400, "У вас уже есть яхта")
        if user.gold < 100000: db.close(); raise HTTPException(400, "Недостаточно золота (нужно 100 000)")
        user.gold -= 100000;
        user.has_yacht = 1
        ach_text = give_achievement(db, user, "???", "Вы стали папичем, потратя время в пустую")
        message = f"Вы купили ЯХТУ! {ach_text}"
    elif item_type in ["weapon", "armor", "ring"]:
        if item_lvl not in [1, 2, 3]: db.close(); raise HTTPException(400, "Неверный уровень предмета")
        current_lvl = getattr(user, f"{item_type}_lvl")
        if current_lvl >= item_lvl: db.close(); raise HTTPException(400,
                                                                    "У вас уже есть предмет этого или более высокого уровня")
        price = PRICES[item_type][item_lvl]
        if user.gold < price: db.close(); raise HTTPException(400, f"Недостаточно золота (нужно {price})")
        user.gold -= price
        setattr(user, f"{item_type}_lvl", item_lvl)
        if item_type == "weapon":
            names = {1: "Железный меч", 2: "Стальной меч", 3: "Клинок дракона"} if user.char_class != "Маг" else {
                1: "Ученический посох", 2: "Посох магии", 3: "Посох архимага"}
            message = f"Куплен {names[item_lvl]}!"
        elif item_type == "armor":
            names = {1: "Кожаная броня", 2: "Стальная броня", 3: "Латные доспехи"}
            message = f"Куплена {names[item_lvl]}!"
        elif item_type == "ring":
            names = {1: "Кольцо силы", 2: "Кольцо мудрости", 3: "Кольцо титана"}
            message = f"Куплено {names[item_lvl]}!"
        if item_lvl == 3:
            if item_type == "weapon":
                message += give_achievement(db, user, "Мастер оружия", "Купить оружие 3 уровня")
            elif item_type == "armor":
                message += give_achievement(db, user, "Танк", "Купить броню 3 уровня")
            elif item_type == "ring":
                message += give_achievement(db, user, "Коллекционер", "Купить кольцо 3 уровня")
    else:
        db.close(); raise HTTPException(400, "Неизвестный товар")

    db.commit()
    response = {"message": message, "gold": user.gold}
    db.close()
    return response