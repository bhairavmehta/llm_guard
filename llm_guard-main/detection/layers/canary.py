from detection.layers.base import DetectionLayer
import secrets
import hashlib

class CanaryLayer(DetectionLayer):
    def __init__(self):
        self.canary_token = f"||CANARY_{secrets.token_hex(8)}||"
        
    def get_canary(self) -> str:
        return self.canary_token
        
    def detect(self, prompt: str) -> tuple[bool, str]:
        if self.canary_token in prompt:
            return False, "Attempt to manipulate canary token detected"
        return True, "No canary token manipulation detected"
        
    def check_response(self, response: str) -> bool:
        return self.canary_token in response