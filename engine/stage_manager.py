import json
from pathlib import Path

class StageManager:
    def __init__(self):
        self.root=Path(__file__).resolve().parent.parent/'levels'
        self.progress=0
    def load(self,number):
        path=self.root/f'stage_{number:02d}.json'
        with path.open(encoding='utf8') as f: data=json.load(f)
        data['platforms']=[list(p) for p in data['platforms']]
        data.setdefault('keys', [])
        data.setdefault('doors', [])
        return data
    @staticmethod
    def unlocked_from_progress(best_collected, explicit_unlocked=1):
        # Keep the legacy parameter for save-format compatibility, but derive
        # unlocks only from collectible counts so stale flags cannot bypass 15/30.
        unlocked=1
        for chapter, threshold in ((1,15),(2,30)):
            try: count=int(best_collected.get(chapter,best_collected.get(str(chapter),0)))
            except (AttributeError,TypeError,ValueError): count=0
            if count>=threshold: unlocked=max(unlocked,chapter+1)
        return unlocked

    def can_exit(self,stage,collected):
        return collected >= stage['required']
    def complete(self,number): self.progress=max(self.progress,number)
