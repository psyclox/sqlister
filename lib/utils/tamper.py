import random
import urllib.parse

def randomcase(payload):
    """
    Randomizes case of characters in payload
    Example: SELECT -> SeLeCt
    """
    ret = []
    for char in payload:
        if random.randint(0, 1):
            ret.append(char.upper())
        else:
            ret.append(char.lower())
    return "".join(ret)

def space2comment(payload):
    """
    Replaces spaces with /**/
    Example: UNION SELECT -> UNION/**/SELECT
    """
    return payload.replace(" ", "/**/")

def urlencode(payload):
    """
    URL encodes the payload
    """
    return urllib.parse.quote(payload)

# Registry of available tampers
TAMPERS = {
    "randomcase": randomcase,
    "space2comment": space2comment,
    "urlencode": urlencode
}

def apply_tampers(payload, tamper_names):
    """
    Apply a list of tamper functions to a payload
    """
    if not tamper_names:
        return payload
        
    names = [n.strip() for n in tamper_names.split(",")]
    processed = payload
    
    for name in names:
        if name in TAMPERS:
            processed = TAMPERS[name](processed)
    
    return processed
