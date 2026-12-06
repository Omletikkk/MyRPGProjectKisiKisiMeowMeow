from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import json

# бдшка. Просто. Все таблицы юзера, боя, чата, ачивок и артефактов.

engine = create_engine("sqlite:///./test.db", connect_args={"check_same_thread": False})
Session = sessionmaker(bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    password_hash = Column(String)
    char_class = Column(String)
    hp = Column(Integer, default=100)
    mana = Column(Integer, default=50)
    gold = Column(Integer, default=0)
    exp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    location = Column(String, default="Деревня")
    potions_hp = Column(Integer, default=2)
    potions_mp = Column(Integer, default=1)
    kills = Column(Integer, default=0)
    weapon_lvl = Column(Integer, default=0)
    armor_lvl = Column(Integer, default=0)
    ring_lvl = Column(Integer, default=0)
    skill1_cd = Column(Integer, default=0)
    skill2_cd = Column(Integer, default=0)
    quest_active = Column(Integer, default=0)
    quest_kills = Column(Integer, default=0)
    talent_points = Column(Integer, default=0)
    talent_war = Column(Integer, default=0)
    talent_def = Column(Integer, default=0)
    rebirths = Column(Integer, default=0)
    endless_record = Column(Integer, default=0)
    endless_wave = Column(Integer, default=0)
    has_god_weapon = Column(Integer, default=0)
    has_yacht = Column(Integer, default=0)

class SessionModel(Base):
    __tablename__ = "sessions"
    token = Column(String, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User")

class Battle(Base):
    __tablename__ = "battles"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    enemy_name = Column(String)
    enemy_hp = Column(Integer)
    enemy_max_hp = Column(Integer)
    enemy_defense = Column(Integer, default=0)
    enemy_damage = Column(Integer, default=10)


#с помощью лямбды делаю деффолт, обрезая дату, и делаю тока время
class ChatMessage(Base):
    __tablename__ = "chat"
    id = Column(Integer, primary_key=True)
    user_name = Column(String)
    text = Column(String)
    created_at = Column(String, default=lambda: datetime.now().strftime("%H:%M:%S"))

class Achievement(Base):
    __tablename__ = "achievements"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    ach_name = Column(String)
    ach_desc = Column(String)

class Artifact(Base):
    __tablename__ = "artifacts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    is_equipped = Column(Boolean, default=False)
    stats_json = Column(String)

Base.metadata.create_all(bind=engine)