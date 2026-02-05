from lib.utils.logger import logger
import urllib.parse
from copy import deepcopy
import time

class TimeTechnique:
    def __init__(self, req_manager):
        self.req_manager = req_manager
        self.sleep_time = 5  # Seconds to sleep

    def check(self, point, payloads):
        logger.info(f"Testing Time-based Blind SQLi on {point['param']}...")
        
        # 1. Establish Baseline Latency
        start = time.time()
        base_resp = self.run_request(point, "")
        end = time.time()
        if not base_resp: return False
        
        baseline_latency = end - start
        
        # Heuristic: if baseline is already very slow (e.g. > 5s), it's hard to test
        if baseline_latency > (self.sleep_time - 1):
            logger.warning(f"Response is too slow for stable time-based testing (Latency: {baseline_latency:.2f}s). Skipping.")
            return False

        for payload in payloads:
            # Note: Payloads in json should have a placeholder or we assume they sleep for ~5s
            # Since we can't easily modify "SLEEP(5)" in a static string without complex parsing/replacement,
            # we assume the user provided payloads match our `self.sleep_time` expectation or are generic "heavy" queries.
            # In a pro tool, we'd format the string: "SLEEP({})".format(self.sleep_time)
            
            start = time.time()
            resp = self.run_request(point, payload)
            end = time.time()
            if not resp: continue
            
            latency = end - start
            
            # Check if duration is significantly longer
            if latency >= (baseline_latency + self.sleep_time - 1.0):
                # Double Check to avoid network spikes
                logger.info(f"Potential Time-based SQLi (Delay: {latency:.2f}s). Verifying...")
                
                start2 = time.time()
                resp2 = self.run_request(point, payload)
                end2 = time.time()
                latency2 = end2 - start2
                
                if latency2 >= (baseline_latency + self.sleep_time - 1.0):
                    logger.success(f"Time-based Blind SQLi detected!")
                    logger.data(f"Payload: {urllib.parse.unquote(payload)}")
                    logger.data(f"Latency: {latency:.2f}s")
                    return True
                    
        return False

    def run_request(self, point, payload):
        # ... (Duplicate logic, should be refactored)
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
            parsed_data = urllib.parse.parse_qs(self.req_manager.data or "")
            parsed_data[point["param"]] = [injected_value]
            new_data = urllib.parse.urlencode(parsed_data, doseq=True)
            return self.req_manager.send(url=req_url, method="POST", data=new_data)
        
        return None
