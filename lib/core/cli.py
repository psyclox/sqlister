import argparse
import sys
from lib.core.settings import VERSION

def parse_args():
    parser = argparse.ArgumentParser(
        description=f"SQLister v{VERSION} - Advanced SQL Injection Scanner & Exploitation Tool",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="Examples:\n"
               "  python sqlister.py -u \"http://target.com/vuln.php?id=1\"\n"
               "  python sqlister.py -u \"http://target.com\" --data \"id=1&submit=true\" --level 3\n"
               "  python sqlister.py -r request.txt --dbs\n"
    )

    # Target Options
    target = parser.add_argument_group("Target", "At least one of these options has to be provided to define the target(s)")
    target.add_argument("-u", "--url", dest="url", help="Target URL (e.g. \"http://www.site.com/vuln.php?id=1\")")
    target.add_argument("-r", "--request", dest="request_file", help="Load HTTP request from a file")

    # Request Options
    request = parser.add_argument_group("Request", "These options can be used to specify how to connect to the target URL")
    request.add_argument("--data", dest="data", help="Data string to be sent through POST (e.g. \"id=1\")")
    request.add_argument("--cookie", dest="cookie", help="HTTP Cookie header value (e.g. \"PHPSESSID=a8d127e..\")")
    request.add_argument("--user-agent", dest="agent", help="HTTP User-Agent header value")
    request.add_argument("--headers", dest="headers", help="Extra headers (e.g. \"Accept-Language: fr\\nETag: 123\")")
    request.add_argument("--proxy", dest="proxy", help="Use a proxy to connect to the target URL")
    request.add_argument("--timeout", dest="timeout", type=int, default=30, help="Seconds to wait before timeout connection (default 30)")
    request.add_argument("--retries", dest="retries", type=int, default=3, help="Retries when the connection timeouts (default 3)")

    # Detection Options
    detection = parser.add_argument_group("Detection", "These options can be used to customize the detection phase")
    detection.add_argument("--level", dest="level", type=int, default=1, choices=[1, 2, 3, 4, 5], help="Level of tests to perform (1-5, default 1)")
    detection.add_argument("--risk", dest="risk", type=int, default=1, choices=[1, 2, 3], help="Risk of tests to perform (1-3, default 1)")

    # Techniques
    techniques = parser.add_argument_group("Techniques", "These options can be used to specify which SQL injection techniques to us")
    techniques.add_argument("--technique", dest="tech", default="BEUST", help="SQL injection techniques to use (default \"BEUST\")\n"
                                                                              "B: Boolean-based blind\n"
                                                                              "E: Error-based\n"
                                                                              "U: Union query-based\n"
                                                                              "S: Stacked queries\n"
                                                                              "T: Time-based blind")

    # Enumeration
    enumeration = parser.add_argument_group("Enumeration", "These options can be used to enumerate the back-end database management system information, structure and data")
    enumeration.add_argument("-b", "--banner", dest="get_banner", action="store_true", help="Retrieve DBMS banner")
    enumeration.add_argument("--current-user", dest="current_user", action="store_true", help="Retrieve DBMS current user")
    enumeration.add_argument("--current-db", dest="current_db", action="store_true", help="Retrieve DBMS current database")
    enumeration.add_argument("--dbs", dest="dbs", action="store_true", help="Enumerate DBMS databases")
    enumeration.add_argument("--tables", dest="tables", action="store_true", help="Enumerate DBMS database tables")
    enumeration.add_argument("--columns", dest="columns", action="store_true", help="Enumerate DBMS database table columns")
    enumeration.add_argument("--dump", dest="dump", action="store_true", help="Dump DBMS database table entries")

    # Advanced
    advanced = parser.add_argument_group("Advanced")
    advanced.add_argument("--payload-file", dest="payload_file", help="Load custom payloads from a file (JSON or line-separated)")
    advanced.add_argument("--tamper", dest="tamper", help="Use given tamper script(s) (comma-separated, e.g. 'space2comment,randomcase')")

    # General
    general = parser.add_argument_group("General")
    general.add_argument("--batch", dest="batch", action="store_true", help="Never ask for user input, use the default behavior")
    general.add_argument("--check-waf", dest="check_waf", action="store_true", help="Check for existence of WAF/IPS")
    general.add_argument("--debug", dest="debug", action="store_true", help="Show debug information")

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)

    return parser.parse_args()
