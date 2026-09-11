from typing import Union

from decouple import config
import requests

KAVE_API_KEY = config("KAVE_API_KEY", cast=str)


def send_lookup_sms(receptor: str, token: Union[str, int], template: str):
    url = f"https://api.kavenegar.com/v1/{KAVE_API_KEY}/verify/lookup.json"
    params = {"receptor": receptor, "token": token, "template": template}
    response = requests.get(url, params=params, timeout=5)
    response.raise_for_status()
    return response.json()
