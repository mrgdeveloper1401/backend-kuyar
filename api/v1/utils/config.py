# TODO, move into module utils
# api/v1/utils/config.py
import secrets
import string


def generate_code(n: int = 6):
    gen_num = [secrets.choice(string.digits) for i in range(n)]
    number = "".join(gen_num)
    return number
