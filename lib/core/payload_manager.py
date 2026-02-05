import json
import os
from lib.core.settings import PAYLOADS_FILE
from lib.utils.logger import logger
from lib.utils.tamper import apply_tampers

class PayloadManager:
    def __init__(self, custom_file=None, tamper=None):
        self.custom_file = custom_file
        self.tamper = tamper
        self.payloads = self.load_payloads()

    def load_payloads(self):
        # 1. Load Custom File if provided
        if self.custom_file:
            if not os.path.exists(self.custom_file):
                logger.error(f"Custom payload file not found: {self.custom_file}")
                return {}
            
            try:
                with open(self.custom_file, "r") as f:
                    content = f.read().strip()
                    # Try to parse as JSON first
                    try:
                       return json.loads(content)
                    except json.JSONDecodeError:
                       # Assume line-separated list, assign to 'custom' category or all categories?
                       # For simplicity, we create a 'custom' category, OR add to all if the tool iterates specific keys.
                       # Our engine iterates specific keys (boolean, error, etc).
                       # So we probably want to assume the user knows what they are doing. 
                       # Let's return a dict where all techniques share the same list
                       lines = [l.strip() for l in content.splitlines() if l.strip()]
                       return {
                           "boolean": lines,
                           "error": lines,
                           "union": lines,
                           "time": lines
                       }
            except Exception as e:
                logger.error(f"Error loading custom payloads: {str(e)}")
                return {}

        # 2. Load Default
        if not os.path.exists(PAYLOADS_FILE):
            logger.error(f"Payload file not found: {PAYLOADS_FILE}")
            return {}
        
        try:
            with open(PAYLOADS_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading payloads: {str(e)}")
            return {}

    def get_payloads(self, technique):
        raw_payloads = self.payloads.get(technique, [])
        if self.tamper:
            return [apply_tampers(p, self.tamper) for p in raw_payloads]
        return raw_payloads
