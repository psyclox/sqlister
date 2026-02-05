from lib.utils.logger import logger
import urllib.parse
from copy import deepcopy
import re

class ErrorTechnique:
    def __init__(self, req_manager):
        self.req_manager = req_manager
        self.errors = {
            "MySQL": [
                r"SQL syntax.*?MySQL",
                r"Warning.*mysql_.*",
                r"valid MySQL result",
                r"check the manual that corresponds to your MySQL server version"
            ],
            "PostgreSQL": [
                r"PostgreSQL.*ERROR",
                r"Warning.*\Wpg_.*",
                r"valid PostgreSQL result",
                r"Npgsql\."
            ],
            "Microsoft SQL Server": [
                r"Driver.* SQL[\-\_\ ]*Server",
                r"OLE DB.* SQL Server",
                r"(\W|\A)SQL Server.*Driver",
                r"Warning.*mssql_.*",
                r"(\W|\A)SQL Server.*[0-9a-fA-F]{8}",
                r"(?s)Exception.*\WSystem\.Data\.SqlClient\."
            ],
            "Microsoft Access": [
                r"Microsoft Access Driver",
                r"JET Database Engine",
                r"Access Database Engine"
            ],
            "Oracle": [
                r"\bORA-[0-9][0-9][0-9][0-9]",
                r"Oracle error",
                r"Oracle.*Driver",
                r"Warning.*\Woci_.*",
                r"Warning.*\Wora_.*"
            ]
        }

    def check(self, point, payloads):
        logger.info(f"Testing Error-based SQLi on {point['param']}...")
        
        for payload in payloads:
            resp = self.run_request(point, payload)
            if not resp:
                continue

            # Check response body against error regexes
            for dbms, regexes in self.errors.items():
                for regex in regexes:
                    if re.search(regex, resp.text, re.I):
                        logger.success(f"Error-based SQLi detected! DBMS: {dbms}")
                        logger.data(f"Payload: {urllib.parse.unquote(payload)}")
                        return True
        return False

    def run_request(self, point, payload):
        req_url = point["base_url"]
        injected_value = point["value"] + payload
        
        if point["place"] == "GET":
            parsed = urllib.parse.urlparse(req_url)
            params = urllib.parse.parse_qs(parsed.query)
            new_params = deepcopy(params)
            new_params[point["param"]] = [injected_value] 
            q_string = urllib.parse.urlencode(new_params, doseq=True)
            new_url = urllib.parse.urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, q_string, parsed.fragment))
            return self.req_manager.send(url=new_url)
            
        elif point["place"] == "POST":
            # Simple assumption of urlencoded post body
            parsed_data = urllib.parse.parse_qs(self.req_manager.data or "")
            parsed_data[point["param"]] = [injected_value]
            new_data = urllib.parse.urlencode(parsed_data, doseq=True)
            return self.req_manager.send(url=req_url, method="POST", data=new_data)
            
        return None
