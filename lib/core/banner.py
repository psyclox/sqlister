import random
from termcolor import colored
from lib.core.settings import VERSION

def banner():
    art = f"""
    ███████╗ ██████╗ ██╗     ██╗███████╗████████╗███████╗██████╗ 
    ██╔════╝██╔═══██╗██║     ██║██╔════╝╚══██╔══╝██╔════╝██╔══██╗
    ███████╗██║   ██║██║     ██║███████╗   ██║   █████╗  ██████╔╝
    ╚════██║██║▄▄ ██║██║     ██║╚════██║   ██║   ██╔══╝  ██╔══██╗
    ███████║╚██████╔╝███████╗██║███████║   ██║   ███████╗██║  ██║
    ╚══════╝ ╚══▀▀═╝ ╚══════╝╚═╝╚══════╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
                                                    v{VERSION}
    """
    print(colored(art, "cyan", attrs=["bold"]))
    print(colored("    [!] Legal Disclaimer: Usage of sqlister for attacking targets", "red"))
    print(colored("    without prior mutual consent is illegal. It is the end user's", "red"))
    print(colored("    responsibility to obey all applicable local, state and federal laws.", "red"))
    print(colored("    Developers assume no liability and are not responsible for any misuse or damage.", "red"))
    print("\n")
