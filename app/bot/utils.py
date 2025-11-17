import secrets
import string

def generate_ref_code(length: int = 8) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def format_balance(balance) -> str:
    if balance is None:
        return "0"
    return f"{float(balance):g}"