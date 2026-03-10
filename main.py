from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from neomodel import config, db
import os

from models import (
    Player, Character, Achievement, Item, Game,
    PlayerCreate, CharacterCreate, ItemCreate,
    GameCreate, AchievementCreate
)

load_dotenv()

config.DATABASE_URL = os.getenv("NEOMODEL_DATABASE_URL")

app = FastAPI(title="Game Graph API")

# -----------------------------
# SERVE SIMPLE HTML UI
# -----------------------------

if os.path.exists("templates"):
    app.mount("/templates", StaticFiles(directory="templates"), name="templates")

@app.get("/")
def home():
    try:
        with open("templates/index.html") as f:
            return HTMLResponse(f.read())
    except FileNotFoundError:
        return {"message": "UI not found"}

# -----------------------------
# CRUD: PLAYERS
# -----------------------------

@app.post("/players")
def create_player(data: PlayerCreate):
    if Player.nodes.get_or_none(name=data.name):
        raise HTTPException(400, "Player already exists")
    player = Player(name=data.name).save()
    return {"player": player.name}

@app.put("/players/{name}")
def update_player(name: str, data: PlayerCreate):
    player = Player.nodes.get_or_none(name=name)
    if not player:
        raise HTTPException(404, "Player not found")
    player.name = data.name
    player.save()
    return {"message": f"Updated player to {player.name}"}

@app.delete("/players/{name}")
def delete_player(name: str):
    player = Player.nodes.get_or_none(name=name)
    if not player:
        raise HTTPException(404, "Player not found")
    player.delete()
    return {"message": f"Player {name} deleted"}

# -----------------------------
# CRUD: GAMES
# -----------------------------

@app.post("/games")
def create_game(data: GameCreate):
    game = Game.get_or_create({"name": data.name})[0]
    if data.genre:
        game.genre = data.genre
        game.save()
    return {"game": game.name}

@app.put("/games/{name}")
def update_game(name: str, data: GameCreate):
    game = Game.nodes.get_or_none(name=name)
    if not game:
        raise HTTPException(404, "Game not found")
    game.name = data.name
    game.genre = data.genre
    game.save()
    return {"message": f"Updated game {game.name}"}

@app.delete("/games/{name}")
def delete_game(name: str):
    game = Game.nodes.get_or_none(name=name)
    if not game:
        raise HTTPException(404, "Game not found")
    game.delete()
    return {"message": f"Game {name} deleted"}

# -----------------------------
# CRUD: CHARACTERS
# -----------------------------

@app.post("/characters")
def create_character(data: CharacterCreate):
    character = Character.get_or_create({"name": data.name})[0]
    return {"character": character.name}

@app.delete("/characters/{name}")
def delete_character(name: str):
    char = Character.nodes.get_or_none(name=name)
    if not char:
        raise HTTPException(404, "Character not found")
    char.delete()
    return {"message": f"Character {name} deleted"}

# -----------------------------
# CRUD: ITEMS
# -----------------------------

@app.post("/items")
def create_item(data: ItemCreate):
    item = Item.get_or_create({"name": data.name})[0]
    if data.item_type:
        item.item_type = data.item_type
        item.save()
    return {"item": item.name}

@app.put("/items/{name}")
def update_item(name: str, data: ItemCreate):
    item = Item.nodes.get_or_none(name=name)
    if not item:
        raise HTTPException(404, "Item not found")
    item.name = data.name
    item.item_type = data.item_type
    item.save()
    return {"message": f"Updated item {item.name}"}

# -----------------------------
# CRUD: ACHIEVEMENTS
# -----------------------------

@app.post("/achievements")
def create_achievement(data: AchievementCreate):
    ach = Achievement.get_or_create({"title": data.title})[0]
    if data.description:
        ach.description = data.description
        ach.save()
    return {"achievement": ach.title}

# -----------------------------
# RELATIONSHIPS (EDGES)
# -----------------------------

@app.post("/players/{player}/play/{game}")
def player_play_game(player: str, game: str):
    p = Player.nodes.get_or_none(name=player)
    g = Game.nodes.get_or_none(name=game)
    if not p or not g:
        raise HTTPException(404, "Player or Game not found")
    p.plays_game.connect(g)
    return {"message": f"{player} plays {game}"}

@app.delete("/players/{player}/play/{game}")
def stop_playing_game(player: str, game: str):
    p = Player.nodes.get_or_none(name=player)
    g = Game.nodes.get_or_none(name=game)
    if p and g:
        p.plays_game.disconnect(g)
        return {"message": f"Relationship removed"}
    raise HTTPException(404, "Nodes not found")

@app.post("/players/{player}/own/{character}")
def player_own_character(player: str, character: str):
    p = Player.nodes.get_or_none(name=player)
    c = Character.nodes.get_or_none(name=character)
    if not p or not c:
        raise HTTPException(404, "Player or Character not found")
    p.owns_character.connect(c)
    return {"message": f"{player} owns {character}"}

@app.post("/characters/{character}/game/{game}")
def character_game(character: str, game: str):
    c = Character.nodes.get_or_none(name=character)
    g = Game.nodes.get_or_none(name=game)
    if not c or not g:
        raise HTTPException(404, "Character or Game not found")
    c.belongs_to.connect(g)
    return {"message": f"{character} belongs to {game}"}

@app.post("/characters/{character}/item/{item}")
def character_item(character: str, item: str):
    c = Character.nodes.get_or_none(name=character)
    i = Item.nodes.get_or_none(name=item)
    if not c or not i:
        raise HTTPException(404, "Character or Item not found")
    c.has_item.connect(i)
    return {"message": f"{character} has item {item}"}

@app.post("/items/{item}/game/{game}")
def item_game(item: str, game: str):
    i = Item.nodes.get_or_none(name=item)
    g = Game.nodes.get_or_none(name=game)
    if not i or not g:
        raise HTTPException(404, "Item or Game not found")
    i.in_game.connect(g)
    return {"message": f"{item} belongs to {game}"}

@app.post("/players/{player}/achievement/{achievement}")
def player_achievement(player: str, achievement: str):
    p = Player.nodes.get_or_none(name=player)
    a = Achievement.nodes.get_or_none(title=achievement)
    if not p or not a:
        raise HTTPException(404, "Player or Achievement not found")
    p.earns_achievement.connect(a)
    return {"message": f"{player} earned {achievement}"}

@app.post("/achievements/{achievement}/game/{game}")
def achievement_game(achievement: str, game: str):
    a = Achievement.nodes.get_or_none(title=achievement)
    g = Game.nodes.get_or_none(name=game)
    if not a or not g:
        raise HTTPException(404, "Achievement or Game not found")
    a.from_game.connect(g)
    return {"message": f"Achievement '{achievement}' linked to '{game}'"}

# -----------------------------
# GRAPH VISUALIZATION DATA
# -----------------------------

@app.get("/graph/all")
def get_graph():
    query = """
    MATCH (n)
    OPTIONAL MATCH (n)-[r]->(m)
    RETURN 
        elementId(n) AS source_id, 
        labels(n)[0] AS source_label, 
        coalesce(n.name, n.title, "Unknown") AS source_name,
        elementId(m) AS target_id, 
        type(r) AS edge_type
    """
    results, meta = db.cypher_query(query)
    nodes_dict = {}
    edges = []

    for row in results:
        source_id, source_label, source_name, target_id, edge_type = row
        if source_id and source_id not in nodes_dict:
            nodes_dict[source_id] = {
                "id": source_id,
                "label": source_name,
                "type": source_label.lower() if source_label else "unknown"
            }
        if edge_type and target_id:
            edges.append({"from": source_id, "to": target_id, "label": edge_type})

    return {"nodes": list(nodes_dict.values()), "edges": edges}