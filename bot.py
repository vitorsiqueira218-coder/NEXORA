#!/usr/bin/env python3
"""NEXORA BOT — coleta ofertas públicas do Mercado Livre e prepara fila para aprovação.
Não publica automaticamente: só ofertas aprovadas E com link de afiliado cadastrado.
"""
import json, os, re, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
QUERIES = [
    ("mouse gamer", "Periféricos"),
    ("teclado mecanico gamer", "Periféricos"),
    ("headset gamer", "Periféricos"),
    ("controle sem fio xbox", "Periféricos"),
    ("ssd nvme 1tb", "PC Gamer"),
    ("memoria ram 16gb", "PC Gamer"),
    ("placa de video", "PC Gamer"),
    ("suporte monitor", "Setup"),
    ("mousepad gamer", "Setup"),
]
MIN_DISCOUNT = float(os.getenv("MIN_DISCOUNT", "10"))
MAX_PER_QUERY = 20

def load(name, default):
    p = DATA / name
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default

def save(name, value):
    (DATA / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def fetch_query(query):
    url = "https://api.mercadolibre.com/sites/MLB/search?q=" + quote(query) + "&limit=" + str(MAX_PER_QUERY)
    req = Request(url, headers={"User-Agent": "NEXORA-OffersBot/1.0 (product price discovery)"})
    with urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    now = datetime.now(timezone.utc).isoformat()
    pending = load("pending.json", {"updated_at": None, "offers": []})
    old = {x.get("item_id"): x for x in pending.get("offers", [])}
    found = {}
    errors = []

    for query, category in QUERIES:
        try:
            data = fetch_query(query)
            for item in data.get("results", []):
                price = item.get("price")
                original = item.get("original_price")
                if not isinstance(price, (int, float)) or not isinstance(original, (int, float)) or original <= price:
                    continue
                discount = round((original - price) / original * 100, 1)
                if discount < MIN_DISCOUNT:
                    continue
                item_id = item.get("id")
                if not item_id:
                    continue
                found[item_id] = {
                    "item_id": item_id,
                    "title": item.get("title", "Produto sem título"),
                    "category": category,
                    "price": round(float(price), 2),
                    "original_price": round(float(original), 2),
                    "discount_pct": discount,
                    "permalink": item.get("permalink", ""),
                    "image": item.get("thumbnail", ""),
                    "currency": item.get("currency_id", "BRL"),
                    "checked_at": now,
                    "source": "Mercado Livre",
                    "status": "pending"
                }
            time.sleep(1.2)
        except Exception as exc:
            errors.append(f"{query}: {type(exc).__name__}: {exc}")

    # Preserve previous pending candidates for review; refresh matching candidates.
    merged = dict(old)
    merged.update(found)
    pending_list = sorted(merged.values(), key=lambda x: x.get("discount_pct", 0), reverse=True)
    save("pending.json", {"updated_at": now, "min_discount_pct": MIN_DISCOUNT, "offers": pending_list[:250], "scan_errors": errors})

    # Public catalog is strictly gated by approval and a manually supplied affiliate URL.
    approved = set(load("approved_ids.json", {"ids": []}).get("ids", []))
    affiliate_links = load("affiliate_links.json", {})
    published = []
    for item_id in approved:
        item = found.get(item_id) or old.get(item_id)
        affiliate_url = affiliate_links.get(item_id)
        if not item or not affiliate_url or not re.match(r"^https://", affiliate_url):
            continue
        public = dict(item)
        public["affiliate_url"] = affiliate_url
        public["status"] = "approved"
        published.append(public)
    published.sort(key=lambda x: x.get("discount_pct", 0), reverse=True)
    save("offers.json", {"updated_at": now, "offers": published})
    print(f"Busca concluída: {len(found)} candidatos; {len(published)} oferta(s) publicada(s); {len(errors)} erro(s).")

if __name__ == "__main__":
    main()
