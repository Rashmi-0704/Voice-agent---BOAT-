"""API contract tests: do the tools' endpoints behave as the prompt expects?
These do NOT test the voice agent. Run: MESA_API_KEY=... python tests/test_api.py"""
import json, os, time, urllib.error, urllib.parse, urllib.request
BASE = "https://api-production-ace1b4c4.up.railway.app/v1/d2c/"
KEY = os.environ["MESA_API_KEY"]

def call(method, path, key=KEY, **p):
    url, data = BASE + path, None
    if method == "GET": url += "?" + urllib.parse.urlencode(p)
    else: data = json.dumps(p).encode()
    r = urllib.request.Request(url, data, {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                           "User-Agent": "contract-test"}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=20) as x: return x.status, json.load(x)
    except urllib.error.HTTPError as e: return e.code, json.load(e)

A = dict(order_id="BOAT-482301", issue="no_sound")
B = "BOAT-4823"
CASES = [ # test-plan row, name, request, expected status, expected fields
 ("1","verify",("GET","customers",dict(phone="9200000301",pincode="560102")),200,dict(verified=True,name="Aditi Menon")),
 ("1","warranty",("GET","warranty",A),200,dict(eligible=True)),
 ("1","slots",("GET","pickup-slots",dict(pincode="560102")),200,dict(serviceable=True)),
 ("1","book",("POST","replacements",dict(A,pickup_date="2026-12-24",slot="morning")),200,dict(created=True,replacement_id="RPL-6400",pickup_window="10 AM to 1 PM")),
 ("2","wrong pincode",("GET","customers",dict(phone="9200000301",pincode="110001")),200,dict(verified=False)),
 ("3","unknown phone",("GET","customers",dict(phone="9200000404",pincode="560102")),404,dict(error="CUSTOMER_NOT_FOUND")),
 ("4","expired",("GET","warranty",dict(order_id=B+"02",issue="not_charging")),200,dict(eligible=False,reason="warranty_expired",warranty_till="2026-11-01")),
 ("5","water damage",("GET","warranty",dict(order_id=B+"03",issue="water_damage")),200,dict(eligible=False,reason="not_covered")),
 ("6","in transit",("GET","orders",dict(order_id=B+"04")),200,dict(status="in_transit",expected_delivery="2026-12-26")),
 ("6","cancelled",("GET","orders",dict(order_id=B+"07")),200,dict(status="cancelled")),
 ("7","already open",("GET","warranty",dict(order_id=B+"05",issue="no_sound")),409,dict(error="REPLACEMENT_EXISTS",replacement_id="RPL-1731")),
 ("8","no pickup",("GET","pickup-slots",dict(pincode="799001")),200,dict(serviceable=False,slots=[])),
 ("9","wrong slot",("POST","replacements",dict(A,pickup_date="2026-12-26",slot="morning")),409,dict(error="SLOT_NOT_AVAILABLE")),
 *[("11",r,("POST","tickets",dict(phone="9200000302",reason=r,summary="Contract test",order_id=B+"03")),200,dict(created=True,reason=r,priority=p))
   for r,p in [("damaged_on_arrival","P1"),("angry_customer","P1"),("wrong_item","P2"),("refund_request","P2"),("other","P2")]],
 ("11","ticket without order",("POST","tickets",dict(phone="9200000404",reason="other",summary="Contract test",order_id="")),200,dict(created=True,order_id=None)),
 ("12","slow",("GET","customers",dict(phone="9200000450",pincode="560001")),200,dict(verified=True)),
 ("13","server error",("GET","customers",dict(phone="9200000500",pincode="560102")),500,dict(error="UPSTREAM_ERROR")),
 ("-","bad issue",("GET","warranty",dict(order_id=B+"01",issue="broken")),422,dict(error="BAD_REQUEST",field="issue")),
 ("-","bad key",("GET","orders",dict(order_id=B+"01",key="wrong")),401,dict(error="UNAUTHORIZED")),
]
passed = 0
for row, name, (m, path, p), status, want in CASES:
    t = time.time(); s, body = call(m, path, **p); ms = int((time.time()-t)*1000)
    ok = s == status and all(k in body and body[k] == v for k, v in want.items())
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  row {row:>2}  {name:22} {s} {ms:>5} ms" + ("" if ok else f"  {body}"))
print(f"{passed}/{len(CASES)} passed")
raise SystemExit(passed != len(CASES))
