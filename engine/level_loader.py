import json, os
def load_level(index):
    path=os.path.join(os.path.dirname(__file__),"..","levels",f"level_{index:02d}.json")
    with open(path,encoding="utf8") as f: return json.load(f)
