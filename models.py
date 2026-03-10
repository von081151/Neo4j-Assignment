from pydantic import BaseModel
from typing import Optional
from neomodel import StructuredNode
from neomodel import StringProperty, IntegerProperty, RelationshipTo


# -------------------------
# NEO4J NODE MODELS
# -------------------------

class Game(StructuredNode):
    name = StringProperty(unique_index=True, required=True)
    genre = StringProperty()


class Character(StructuredNode):
    name = StringProperty(unique_index=True, required=True)

    # Character belongs to a game
    belongs_to = RelationshipTo('Game', 'CHARACTER_OF')

    # Character has items
    has_item = RelationshipTo('Item', 'HAS_ITEM')


class Item(StructuredNode):
    name = StringProperty(unique_index=True, required=True)
    item_type = StringProperty()

    # Item belongs to a game
    in_game = RelationshipTo('Game', 'IN_GAME')


class Achievement(StructuredNode):
    title = StringProperty(unique_index=True, required=True)
    description = StringProperty()
    points = IntegerProperty(default=10)

    # Achievement belongs to game (already existed)
    from_game = RelationshipTo('Game', 'FROM_GAME')
    
    # NEW: Achievement relates to a character
    for_character = RelationshipTo('Character', 'FOR_CHARACTER')
    

class Player(StructuredNode):
    name = StringProperty(unique_index=True, required=True)

    plays_game = RelationshipTo('Game', 'PLAYS')
    owns_character = RelationshipTo('Character', 'OWNS')
    earns_achievement = RelationshipTo('Achievement', 'EARNS')


# -------------------------
# PYDANTIC SCHEMAS
# -------------------------

class PlayerCreate(BaseModel):
    name: str


class GameCreate(BaseModel):
    name: str
    genre: Optional[str] = None


class CharacterCreate(BaseModel):
    name: str


class ItemCreate(BaseModel):
    name: str
    item_type: Optional[str] = None


class AchievementCreate(BaseModel):
    title: str
    description: Optional[str] = None