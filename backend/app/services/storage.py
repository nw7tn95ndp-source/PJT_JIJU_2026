from abc import ABC, abstractmethod
from pathlib import Path


class StorageProvider(ABC):
    @abstractmethod
    def save(self, name: str, content: bytes) -> str:
        raise NotImplementedError


class LocalStorageProvider(StorageProvider):
    def __init__(self, root: str = "./uploads"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, content: bytes) -> str:
        target = self.root / name
        target.write_bytes(content)
        return str(target)
