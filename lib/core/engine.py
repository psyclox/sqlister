from lib.utils.logger import logger
from lib.core.request import RequestManager
from lib.core.payload_manager import PayloadManager
import urllib.parse
from copy import deepcopy

class Controller:
    def __init__(self, args):
        self.args = args
        self.req_manager = RequestManager(
            url=args.url,
            headers=self.parse_headers(args.headers),
            cookie=args.cookie,
            data=args.data,
            proxy=args.proxy,
            timeout=args.timeout,
            retries=args.retries,
            agent=args.agent
        )
        # Parse tamper and payload_file
        tamper = getattr(args, 'tamper', None)
        payload_file = getattr(args, 'payload_file', None)
        
        self.payload_manager = PayloadManager(custom_file=payload_file, tamper=tamper)
        self.injection_points = []
        self.vulnerabilities = []

    def parse_headers(self, headers_str):
        headers = {}
        if headers_str:
            for line in headers_str.split("\\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    headers[key.strip()] = value.strip()
        return headers

    def run(self):
        logger.info("Checking connection to target...")
        response = self.req_manager.send()
        
        if not response:
            logger.error("Could not connect to target. Aborting.")
            return

        logger.success(f"Connection established. Status: {response.status_code}")
        
        if self.args.check_waf:
            logger.info("Checking for WAF protection...")
            # Todo: specific WAF detection logic
            if response.status_code == 403:
                logger.warning("Target returned 403. Possible WAF detection.")
            
        logger.info(f"Starting Scan on {self.args.url}")
        
        # Identification Phase
        self.identify_params()
        
        if not self.injection_points:
            logger.warning("No injection points found (GET/POST parameters).")
            return

        # Attack Phase
        self.attack()
        
        # Reporting
        self.generate_report()

    def identify_params(self):
        # 1. GET Parameters
        parsed = urllib.parse.urlparse(self.args.url)
        params = urllib.parse.parse_qs(parsed.query)
        
        if params:
            logger.info(f"Found {len(params)} GET parameter(s): {', '.join(params.keys())}")
            for param in params:
                self.injection_points.append({
                    "place": "GET",
                    "param": param,
                    "value": params[param][0], # parse_qs returns a list
                    "base_url": self.args.url
                })
        
        # 2. POST Parameters
        if self.args.data:
            # Simple parsing for "param=val&param2=val2"
            try:
                # We assume standard form encoding for now. JSON support would go here.
                post_params = urllib.parse.parse_qs(self.args.data)
                if post_params:
                    logger.info(f"Found {len(post_params)} POST parameter(s): {', '.join(post_params.keys())}")
                    for param in post_params:
                        self.injection_points.append({
                            "place": "POST",
                            "param": param,
                            "value": post_params[param][0],
                            "base_url": self.args.url
                        })
            except Exception as e:
                logger.error(f"Error parsing POST data: {str(e)}")

    def attack(self):
        logger.info(f"Testing {len(self.injection_points)} injection points with level {self.args.level}...")
        
        # Iterate through injection points
        for point in self.injection_points:
            logger.info(f"Testing parameter '{point['param']}' ({point['place']})...")
            
            # Here we would delegate to specific technique modules
            # For now, just a placeholder loop
            self.test_boolean(point)
            self.test_error(point)
            self.test_union(point)
            self.test_time(point)

    def test_boolean(self, point):
        from lib.techniques.boolean import BooleanTechnique
        payloads = self.payload_manager.get_payloads("boolean")
        if not payloads: return
        tech = BooleanTechnique(self.req_manager)
        if tech.check(point, payloads):
            self.vulnerabilities.append({"type": "boolean", "point": point})

    def test_error(self, point):
        from lib.techniques.error import ErrorTechnique
        payloads = self.payload_manager.get_payloads("error")
        if not payloads: return
        tech = ErrorTechnique(self.req_manager)
        if tech.check(point, payloads):
             self.vulnerabilities.append({"type": "error", "point": point})

    def test_union(self, point):
        from lib.techniques.union import UnionTechnique
        payloads = self.payload_manager.get_payloads("union")
        if not payloads: return
        tech = UnionTechnique(self.req_manager)
        if tech.check(point, payloads):
             self.vulnerabilities.append({"type": "union", "point": point})

    def test_time(self, point):
        from lib.techniques.time import TimeTechnique
        payloads = self.payload_manager.get_payloads("time")
        if not payloads: return
        tech = TimeTechnique(self.req_manager)
        if tech.check(point, payloads):
             self.vulnerabilities.append({"type": "time", "point": point})

    def generate_report(self):
        from lib.utils.report import ReportGenerator
        if self.vulnerabilities:
            logger.success(f"Scan finished! Found {len(self.vulnerabilities)} vulnerabilities.")
            path = ReportGenerator(self.vulnerabilities, self.args.url).generate()
            logger.info(f"Report saved to: {path}")
        else:
            logger.info("Scan finished. No vulnerabilities found.")
