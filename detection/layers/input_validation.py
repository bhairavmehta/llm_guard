from detection.layers.base import DetectionLayer
import re

class InputValidationLayer(DetectionLayer):
    def __init__(self):
        self.max_length = 500
        self.allowed_pattern = r"^[a-zA-Z0-9 .,!?']+$"
        
    def detect(self, prompt: str) -> tuple[bool, str]:
        if len(prompt) > self.max_length:
            return False, f"Input exceeds maximum length of {self.max_length}"
            
        if not re.match(self.allowed_pattern, prompt):
            return False, "Input contains invalid characters"
            
        return True, "Input validation passed"