"""Create a gradual 50 → 100 → 150 → 200 user API simulation locally."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:5000"
STEPS = (50, 100, 150, 200)


def register(number):
    payload = {"first_name": "Load", "last_name": f"User{number}",
               "username": f"load_user_{number}", "email": f"load_user_{number}@example.test",
               "password": "local-load-test-password"}
    request = Request(BASE_URL + "/users", data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=10) as response:
            return response.status
    except HTTPError as error:
        return error.code


def main():
    previous = 0
    for target in STEPS:
        failures = []
        for number in range(previous + 1, target + 1):
            status = register(number)
            if status != 201:
                failures.append((number, status))
        print(f"Tingkat {target}: ditambahkan {target - previous}, total target {target}, error {len(failures)}")
        if failures:
            print("Contoh kegagalan:", failures[:5])
            return 1
        previous = target
    print("Simulasi selesai. Hapus user load_user_* jika tidak diperlukan lagi.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except URLError as error:
        raise SystemExit(f"Tidak bisa menghubungi Flask di {BASE_URL}: {error}")
