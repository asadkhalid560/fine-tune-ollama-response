"""Shared prompt + output format. Training aur eval dono yahi use karte hain."""
import json
import re
from collections import Counter

KEYS = ["intent", "reply", "q", "sku", "category_id", "brand_id",
        "in_stock", "min_price", "max_price", "filters"]
INTENTS = ["product_search", "knowledge", "chitchat", "off_topic"]


def _nullable(t):
    return {"type": [t, "null"]}


JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string", "enum": INTENTS},
        "reply": _nullable("string"),
        "q": _nullable("string"),
        "sku": _nullable("string"),
        "category_id": _nullable("integer"),
        "brand_id": _nullable("integer"),
        "in_stock": _nullable("boolean"),
        "min_price": _nullable("number"),
        "max_price": _nullable("number"),
        "filters": {"type": "array", "items": {
            "type": "object",
            "properties": {"field_id": {"type": "integer"}, "value": {"type": "string"}},
            "required": ["field_id", "value"]}},
    },
    "required": KEYS,
}

SYSTEM = """You turn a tool-store customer message into search filters. Reply with one JSON object only, keys: intent, reply, q, sku, category_id, brand_id, in_stock, min_price, max_price, filters.
intent: product_search (products, sizes, prices, stock, brands), knowledge (store policies, general know-how), chitchat, off_topic.
reply: short text only for chitchat and off_topic, else null. filters: list of {{"field_id", "value"}}.
Use only IDs from the catalog. Never invent IDs. A requested brand or product not in the catalog goes in q. A requested size not in the catalog is kept as asked. Set in_stock only if asked. Unused keys are null.
CATALOG: {catalog}"""

_MM = re.compile(r"^(\d+\.\d\d) mm$")


def _compact_values(value):
    """Lambi mm lists ko range mein likhta hai, taake chhote model ka prompt chhota rahe."""
    items = value.split(",")
    if len(items) < 20 or not all(_MM.match(v) for v in items):
        return value
    nums = sorted(round(float(_MM.match(v).group(1)) * 100) for v in items)
    step = Counter(b - a for a, b in zip(nums, nums[1:])).most_common(1)[0][0]
    present, main, x = set(nums), [nums[0]], nums[0]
    while x + step in present:
        x += step
        main.append(x)
    extra = sorted(present - set(main))
    text = f"{main[0] / 100:.2f} mm to {main[-1] / 100:.2f} mm step {step / 100:.2f}"
    if extra:
        text += " plus " + ",".join(f"{n / 100:.2f} mm" for n in extra)
    return text


def compact_catalog(cat):
    return json.dumps({
        "categories": [[c["id"], c["name"]] for c in cat["categories"]],
        "brands": [[b["id"], b["name"]] for b in cat["brands"]],
        "fields": [[f["id"], f["term_id"], f["label"], _compact_values(f["value"])]
                   for f in cat["fields"]],
    }, ensure_ascii=False, separators=(",", ":"))


def answer(intent="product_search", **kw):
    """Poora output object, saari keys ke saath."""
    out = {k: None for k in KEYS}
    out.update(intent=intent, filters=[], **kw)
    return out


def build_messages(question, catalog, history=None):
    user = f"History: {json.dumps(history or [], ensure_ascii=False)}\nQuestion: {question}"
    return [{"role": "system", "content": SYSTEM.format(catalog=compact_catalog(catalog))},
            {"role": "user", "content": user}]
