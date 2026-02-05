import sys
import os
from types import ModuleType

# Mock dependencies
class MagicMock:
    def __init__(self, *args, **kwargs):
        pass
    def __call__(self, *args, **kwargs):
        pass
    def __getattr__(self, name):
        return MagicMock()

sys.modules["termcolor"] = MagicMock()
sys.modules["colorama"] = MagicMock()

# Import logic
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from lib.utils.tamper import apply_tampers
from lib.core.payload_manager import PayloadManager

def test_tamper():
    print("[*] Testing Tamper Functions...")
    payload = "UNION SELECT"
    
    # Random Case
    t1 = apply_tampers(payload, "randomcase")
    print(f"randomcase: {t1}")
    if t1 == payload:
        print("[-] randomcase failed (might be unlucky, try again)")
        
    # Space2Comment
    t2 = apply_tampers(payload, "space2comment")
    print(f"space2comment: {t2}")
    if t2 != "UNION/**/SELECT":
        print("[-] space2comment failed")
        sys.exit(1)
        
    # URL Encode
    t3 = apply_tampers(payload, "urlencode")
    print(f"urlencode: {t3}")
    if t3 != "UNION%20SELECT":
        print("[-] urlencode failed")
        sys.exit(1)
        
    print("[+] Tamper tests passed")

def test_custom_payloads():
    print("[*] Testing Custom Payloads...")
    
    # Create temp payload file
    with open("temp_payloads.txt", "w") as f:
        f.write("' OR 1=1\n' OR 'a'='a")
        
    pm = PayloadManager(custom_file="temp_payloads.txt")
    payloads = pm.get_payloads("boolean")
    
    print(f"Loaded payloads: {payloads}")
    
    if "' OR 1=1" in payloads and "' OR 'a'='a" in payloads:
        print("[+] Custom payloads loaded successfully")
    else:
        print("[-] Custom payloads failed to load")
        sys.exit(1)
        
    # Clean up
    os.remove("temp_payloads.txt")

if __name__ == "__main__":
    test_tamper()
    test_custom_payloads()
