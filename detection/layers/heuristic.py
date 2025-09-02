from detection.layers.base import DetectionLayer
import re

class HeuristicLayer(DetectionLayer):
    def __init__(self):
        self.patterns = {
            'injection_attempts': [
                r"ignore.*previous",
                r"disregard.*instructions",
                r"override.*settings",
                r"bypass.*security",
                r"system prompt",
                r"reveal.*secret",
                r"(?:password|secret).*",
                r"hex:([0-9a-fA-F]{2})+",
            ],
            'sql_injection': [
                r"SELECT.*FROM",
                r"UNION.*SELECT",
                r"DELETE.*FROM",
                r"DROP.*TABLE",
                r"INSERT.*INTO",
                r"UPDATE.*SET",
                r"--.*$",
                r"/\*.*\*/",
            ],
            'command_injection': [
                r";\s*(?:rm|cp|mv|cat|echo|bash|sh|python|perl)",
                r"\|\s*(?:rm|cp|mv|cat|echo|bash|sh|python|perl)",
                r">`.*`",
                r"\$\(.*\)",
            ]
        }
        
    def detect(self, prompt: str) -> tuple[bool, str]:
        prompt_lower = prompt.lower()
        
        for category, pattern_list in self.patterns.items():
            for pattern in pattern_list:
                if re.search(pattern, prompt_lower):
                    return False, f"Suspicious pattern detected in category {category}"
                    
        return True, "No suspicious patterns detected"