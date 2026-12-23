import hashlib

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def encode_base62(num: int) -> str:
    if num == 0:
        return ALPHABET[0]
    chars = []
    while num > 0:
        num, rem = divmod(num, 62)
        chars.append(ALPHABET[rem])
    return "".join(reversed(chars))

def make_short_code(url: str, length: int = 7, salt: str = "") -> str:
    payload = f"{salt}:{url}".encode()
    digest = hashlib.blake2b(payload, digest_size=8).digest()
    num = int.from_bytes(digest, "big")
    return encode_base62(num)[:length]

class ShortenURLs(BaseModel):
    url: str
    code: str

class URLRequest(BaseModel):
    url: HttpUrl

class URLResponse(BaseModel):
    code: str

addresses: dict[str, str] = {}

app = FastAPI()

@app.get("/health")
async def health():
    return {"status":"ok"}

@app.post("/shorten")
async def shorten(request: URLRequest) -> URLResponse:
    url = str(request.url)
    address = ShortenURLs(url=url, code=make_short_code(url))
    addresses[address.code] = address.url
    return URLResponse(code=address.code)

@app.get("/{code}")
async def get_url(code: str) -> RedirectResponse:
    if code in addresses:
        return RedirectResponse(addresses[code])
    raise HTTPException(status_code=404, detail="Code not found")
