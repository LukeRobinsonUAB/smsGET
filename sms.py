#pip install requests
#pip install python-dotenv
import requests
import time
import os

def load_dotenv(dotenv_path: str = ".env"):
    if not os.path.exists(dotenv_path):
        return
    with open(dotenv_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

load_dotenv()
API_KEY = os.getenv("API_KEY")

BASE_URL = "https://api.grizzlysms.com/stubs/handler_api.php"

def get_number(service: str, country: int = 187):
    resp = requests.get(BASE_URL, params={
        "api_key": API_KEY,
        "action": "getNumber",
        "service": service,
        "country": country,
    })
    text = resp.text
    if not text.startswith("ACCESS_NUMBER"):
        raise Exception(f"Failed to get number: {text}")
    
    _, activation_id, phone = text.split(":")
    return activation_id, phone

def set_status(activation_id: str, status: int):
    resp = requests.get(BASE_URL, params={
        "api_key": API_KEY,
        "action": "setStatus",
        "id": activation_id,
        "status": status,
    })
    return resp.text

def get_status(activation_id: str):
    resp = requests.get(BASE_URL, params={
        "api_key": API_KEY,
        "action": "getStatus",
        "id": activation_id,
    })
    return resp.text

def wait_for_sms(activation_id: str, timeout: int = 120, interval: int = 10):
    print(f"Waiting for SMS (up to {timeout}s)...")
    elapsed = 0
    while elapsed < timeout:
        status = get_status(activation_id)
        print(f" Status: {status}")

        if status.startswith("STATUS_OK"):
            code = status.split(":")[1]
            return code
        elif status in ("STATUS_CANCEL", "STATUS_BANNED"):
            raise Exception(f"Activation ended: {status}")

        time.sleep(interval)
        elapsed += interval
    raise TimeoutError("SMS not received in time")

if __name__ == "__main__":
    SERVICE = "bz"

    activation_id, phone = get_number(SERVICE, country=187)
    print(f"Phone number: +{phone}")
    print(f"Activation ID: {activation_id}")

    set_status(activation_id, 1)

    try:
        code = wait_for_sms(activation_id, timeout=220)
        print(f"\n SMS Code received: {code}")
        set_status(activation_id, 8)
    except Exception as e:
        print(f"\n Error: {e}")
        set_status(activation_id, 6) #Refunds