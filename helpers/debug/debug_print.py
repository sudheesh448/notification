

def debug_print(message: str, color: str = "yellow", bold: bool = False) -> None:
    """
    Prints debug messages with colored and bold output if DEBUG is enabled.

    Args:
        message (str): Message to print.
        color (str): One of ['red', 'green', 'yellow', 'blue', 'cyan', 'magenta', 'white'].
        bold (bool): Whether to make the text bold.
    """
    color_codes = {
        "black": "\033[30m",
        "red": "\033[31m",
        "error": "\033[31m",
        "green": "\033[32m",
        "success": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "info": "\033[34m",
        "magenta": "\033[35m",
        "warning": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        # Bright colors
        "bright_black": "\033[90m",
        "bright_red": "\033[91m",
        "bright_green": "\033[92m",
        "bright_yellow": "\033[93m",
        "bright_blue": "\033[94m",
        "bright_magenta": "\033[95m",
        "bright_cyan": "\033[96m",
        "bright_white": "\033[97m",
    }

    color_code = color_codes.get(color.lower(), "\033[33m")  # default: yellow
    bold_code = "\033[1m" if bold else ""
    reset = "\033[0m"

    print(f"{bold_code}{color_code}[DEBUG] {message}{reset}")
