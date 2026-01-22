class Account:
    def __init__(self, raw: dict):
        self.id = raw["id"]
        self.name = raw["name"]

        self.projects = {
            k: v for k, v in raw.items()
            if k not in ("id", "name")
        }

    def is_enabled(self, project: str) -> bool:
        return bool(self.projects.get(project))
