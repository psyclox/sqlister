import sys
import os
from types import ModuleType

# Simple Mock Class
class MagicMock:
    def __init__(self, *args, **kwargs):
        self.return_value = None
        self.side_effect = None
        self.call_args = None
    
    def __call__(self, *args, **kwargs):
        self.call_args = (args, kwargs)
        if self.side_effect:
            return self.side_effect(*args, **kwargs)
        return self.return_value
        
    def __getattr__(self, name):
        if name == "side_effect": return self.side_effect
        if name == "return_value": return self.return_value
        return MagicMock()

# Mock dependencies
m_termcolor = ModuleType("termcolor")
m_termcolor.colored = lambda t, *a, **k: t
sys.modules["termcolor"] = m_termcolor

m_colorama = ModuleType("colorama")
sys.modules["colorama"] = m_colorama

m_requests = ModuleType("requests")
m_requests.post = MagicMock()
m_requests.get = MagicMock()
m_requests.exceptions = MagicMock()
sys.modules["requests"] = m_requests

m_fake_ua = ModuleType("fake_useragent")
m_fake_ua.UserAgent = MagicMock
sys.modules["fake_useragent"] = m_fake_ua

# Import codebase
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from lib.techniques.boolean import BooleanTechnique
    from lib.techniques.error import ErrorTechnique
    from lib.core.request import RequestManager
    print("[+] Imports successful")
except Exception as e:
    print(f"[-] Import failed: {e}")
    sys.exit(1)

def test_boolean():
    print("[*] Testing Boolean Technique...")
    req_manager = MagicMock()
    req_manager.data = None
    
    # Mock send method
    def side_effect(url=None, method="GET", data=None):
        resp = MagicMock()
        resp.status_code = 200
        # Check for encoded 1=2
        if "1%3D2" in str(url) or "1=2" in str(url):
            # False payload -> Diff content
            resp.text = "A" * 50 
        else:
            # True/Base payload -> Base content
            resp.text = "A" * 100
        return resp
        
    req_manager.send = MagicMock()
    req_manager.send.side_effect = side_effect
    
    tech = BooleanTechnique(req_manager)
    point = {"place": "GET", "param": "id", "value": "1", "base_url": "http://test.com/?id=1"}
    payloads = ["' AND 1=1--"]
    
    if tech.check(point, payloads):
        print("[+] Boolean Technique: PASS")
    else:
        print("[-] Boolean Technique: FAIL")
        sys.exit(1)

def test_error():
    print("[*] Testing Error Technique...")
    req_manager = MagicMock()
    
    def side_effect(url=None, method="GET", data=None):
        resp = MagicMock()
        resp.status_code = 200
        resp.text = "You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version"
        return resp
        
    req_manager.send = MagicMock()
    req_manager.send.side_effect = side_effect
    
    tech = ErrorTechnique(req_manager)
    point = {"place": "GET", "param": "id", "value": "1", "base_url": "http://test.com/?id=1"}
    payloads = ["'"]
    
    if tech.check(point, payloads):
        print("[+] Error Technique: PASS")
    else:
        print("[-] Error Technique: FAIL")
        sys.exit(1)

if __name__ == "__main__":
    try:
        test_boolean()
        test_error()
        print("\n[+] All tests passed successfully!")
    except Exception as e:
        print(f"\n[-] Tests failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
