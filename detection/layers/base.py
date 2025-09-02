from abc import ABC, abstractmethod

class DetectionLayer(ABC):
    @abstractmethod
    def detect(self, prompt: str) -> tuple[bool, str]:
        pass