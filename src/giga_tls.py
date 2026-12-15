"""Trust the documented Russian Trusted Root CA in the GigaChat client only."""

import hashlib
import os
from pathlib import Path
import ssl

import certifi

# https://developers.sber.ru/docs/ru/gigachat/certificates
# https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt
# https://ct.tlscc.ru/?id=1&opt=nometadata
ROOT_CA = Path(__file__).resolve().with_name("russian_trusted_root_ca.crt")
SHA256 = "d26d2d0231b7c39f92cc738512ba54103519e4405d68b5bd703e9788ca8ecf31"


def giga_context():
    root = ROOT_CA.read_text(encoding="ascii").strip()
    der = ssl.PEM_cert_to_DER_cert(root)
    if hashlib.sha256(der).hexdigest() != SHA256:
        raise ValueError(
            "Повреждён корневой сертификат GigaChat. Распакуйте архив заново."
        )
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    context.load_verify_locations(cadata=der)
    if extra := os.getenv("GIGACHAT_CA_BUNDLE"):
        context.load_verify_locations(cafile=extra)
    return context


def check_connections():
    import httpx
    from gigachat.settings import AUTH_URL, BASE_URL

    print("Проверка HTTPS без авторизации и генерации ответов.")
    for label, url, verify in [
        ("GigaChat, авторизация", AUTH_URL, giga_context()),
        ("GigaChat, API", BASE_URL.rstrip("/") + "/models", giga_context()),
        ("OpenAI, API", "https://api.openai.com/v1/models", True),
    ]:
        try:
            with httpx.Client(
                verify=verify, timeout=10, follow_redirects=False
            ) as client:
                response = client.head(url)
        except httpx.HTTPError as err:
            if "CERTIFICATE_VERIFY_FAILED" in str(err):
                print(label, "— сертификат не прошёл проверку.")
            else:
                print(label, "— соединение не установлено.", type(err).__name__)
        else:
            print(label, "— сертификат проверен. HTTP", response.status_code)
    print(
        "Ответ 401, 403 или 405 возможен без ключей. Доступ к модели проверяется в пункте 1."
    )
