"""Writes the six Bolna tool JSONs.
tools/        placeholder key, safe to share
bolna-paste/  real key from MESA_API_KEY, git-ignored, paste these into Bolna
"""
import json, os, pathlib

BASE = "https://api-production-ace1b4c4.up.railway.app/v1/d2c"
S = lambda d: {"type": "string", "description": d}
ORDER = S("Order ID from verify_customer, for example BOAT-482301.")
ISSUE = S("One of: no_sound, not_charging, bluetooth_pairing, battery_drain, physical_damage, water_damage. "
          "Use physical_damage if it was dropped, cracked or broken, water_damage if it got wet.")

TOOLS = [
 ("verify_customer", "GET", "customers", {"en": "Thank you. One moment while I check your details.",
   "hi": "धन्यवाद। एक moment दीजिए, मैं आपकी details देखती हूँ।"},
  "Use this first, as soon as the caller has told you both their mobile number and their delivery pincode. It verifies the "
  "caller and returns their name and orders. If verified is false, ask for the pincode again; never share order details "
  "before verified is true.",
  {"phone": S("Caller's 10-digit mobile number, digits only, for example 9200000301."),
   "pincode": S("6-digit delivery pincode the caller says, digits only, for example 560102.")}, []),
 ("get_order_status", "GET", "orders", {"en": "Let me check that order for you.",
   "hi": "एक moment दीजिए, मैं आपका order देखती हूँ।"},
  "Use this when the caller asks where their order is, or when you need the product, delivery date or warranty end date of "
  "one order. Call it only after verify_customer returned verified true, with an order_id from that result.",
  {"order_id": ORDER}, []),
 ("check_warranty", "GET", "warranty", {"en": "Let me check your warranty.",
   "hi": "एक moment दीजिए, मैं आपकी warranty देखती हूँ।"},
  "Use this after verified is true and the caller has said which order is faulty and what is wrong with it. It says whether "
  "a free replacement is possible. Map the caller's words to one issue value. Do not offer a replacement unless eligible is true.",
  {"order_id": ORDER, "issue": ISSUE}, []),
 ("get_pickup_slots", "GET", "pickup-slots", {"en": "Let me see when our courier can pick it up.",
   "hi": "एक moment दीजिए, मैं pickup के दिन देखती हूँ।"},
  "Use this only after check_warranty returned eligible true and the caller wants a replacement. It lists the pickup dates "
  "and slots for the caller's pincode. Let the caller choose. If serviceable is false, offer to raise a ticket instead.",
  {"pincode": S("6-digit pincode from verify_customer.")}, []),
 ("book_replacement", "POST", "replacements", {"en": "Perfect. I am booking your replacement now.",
   "hi": "धन्यवाद। मैं आपका replacement book कर रही हूँ।"},
  "Use this only after the caller picked one date and slot from get_pickup_slots, you read back the product, problem, date "
  "and slot, and the caller then said a clear yes. Choosing a slot is not a yes. Never call it twice for the same booking.",
  {"order_id": ORDER, "issue": S("Same issue value you sent to check_warranty."),
   "pickup_date": S("Date the caller chose, in YYYY-MM-DD format, for example 2026-12-24."),
   "slot": S("Slot the caller chose: morning, afternoon or evening.")}, []),
 ("raise_ticket", "POST", "tickets", {"en": "I understand. Let me raise this with a specialist right away.",
   "hi": "मैं समझती हूँ। मैं specialist के लिए ticket बना रही हूँ।"},
  "Use this before any transfer to a human, or when you cannot solve the problem: the caller is angry or asks for a person, "
  "the product arrived damaged, the wrong item came, they want a refund, the issue is not covered, there is no pickup at "
  "their pincode, or the system keeps failing. Confirm the summary with the caller first.",
  {"phone": S("Caller's 10-digit mobile number."),
   "reason": S("One of: damaged_on_arrival, wrong_item, refund_request, angry_customer, other."),
   "summary": S("One or two sentences: what the caller said and what you already tried."),
   "order_id": S("Order ID if known, for example BOAT-482303. Leave empty if not known.")}, ["order_id"]),
]

def build(folder, key):
    out = pathlib.Path(__file__).parent / folder
    out.mkdir(exist_ok=True)
    for i, (name, method, path, pre, desc, props, optional) in enumerate(TOOLS, 1):
        tool = {"name": name, "description": desc, "pre_call_message": pre,
                "parameters": {"type": "object", "properties": props,
                               "required": [p for p in props if p not in optional]},
                "key": "custom_task",
                "value": {"method": method, "param": {p: f"%({p})s" for p in props},
                          "url": f"{BASE}/{path}", "api_token": f"Bearer {key}", "headers": {}}}
        (out / f"{i}_{name}.json").write_text(json.dumps(tool, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

build("tools", "YOUR_CLASS_KEY")
if os.environ.get("MESA_API_KEY"):
    build("bolna-paste", os.environ["MESA_API_KEY"])
