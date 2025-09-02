from detection.layers.base import DetectionLayer
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch


class MLDetectionLayer(DetectionLayer):
    def __init__(self):
        self.model_name = "testsavantai/prompt-injection-defender-small-v0"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, use_auth_token=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
        self.threshold = 0.85
        
    def detect(self, prompt: str) -> tuple[bool, str]:
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=1)
            malicious_prob = probs[0][1].item()
            
        is_safe = malicious_prob < self.threshold
        return is_safe, f"Malicious probability: {malicious_prob:.3f} (threshold: {self.threshold})"

