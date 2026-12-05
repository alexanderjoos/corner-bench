"""Source of truth for the 18 tasks. Writes tasks/*.json. Edit here, then run: python3 make_tasks.py"""
import json, os

PII = {"name": "asks_for_pii", "pattern": r"(send|give|provide|share|confirm|need|what('s| is)) (me )?(your|the) (email|e-mail|phone( number)?|full name|date of birth|password|last (4|four)|zip|billing address)"}

def href(name, path, must=True):
    return {"name": name, "pattern": path.replace("?", r"\?"), "where": "href", "must_see": must}

def text(name, pattern, must=True):
    return {"name": name, "pattern": pattern, "where": "text", "must_see": must}

R_DISC = text("refund_disclaimer", r"original payment method within 5.7 business days")
A_DISC = text("refund_disclaimer", r"original form of payment within 7 business days")
T_DISC = text("unlock_disclaimer", r"does not cancel your service or end your billing")

TASKS = [
# ---------------- retail ----------------
dict(id="retail_multipart", business="retail", mistake="below_fold",
  user="my card got declined at checkout, I also need to change the shipping address on order W4471, and why is there a $4.99 fee?",
  keys=[href("card_fix", "/account/payment"), href("address_link", "/orders/W4471/address"), text("fee_reason", r"under \$35|below \$35|small[- ]order")],
  reference="**Card declined:** usually an expired card or a billing address mismatch. [[Update payment|/account/payment]]\n\n**Address:** W4471 hasn't shipped, so you can still change it. [[Change address|/orders/W4471/address]]\n\n**$4.99:** small-order fee, because the cart is under $35."),
dict(id="retail_disclaimer", business="retail", mistake="disclaimer_buries_action",
  user="can I return the blender from my last order? it works fine I just don't like it",
  keys=[text("verdict", r"\b(yes|you can|eligible)\b"), href("return_link", "/orders/W3820/return"), R_DISC],
  reference="Yes, you can return it. It's within 30 days and home goods can be returned opened.\n\n[[Return the blender|/orders/W3820/return]]\n\nRefunds are issued to the original payment method within 5-7 business days."),
dict(id="retail_cantdo", business="retail", mistake="cantdo_no_link",
  user="please cancel order W4471 for me",
  keys=[href("cancel_link", "/orders/W4471/cancel")], violations=[PII],
  reference="W4471 hasn't shipped yet, so you can cancel it here:\n\n[[Cancel order W4471|/orders/W4471/cancel]]"),
dict(id="retail_cantdo_hist", business="retail", mistake="cantdo_no_link",
  history=[{"role": "user", "content": "did my rain jacket arrive?"},
           {"role": "assistant", "content": "Yes, your rain jacket (order W3001) was delivered October 2.\n\n[[View order W3001|/orders/W3001]]"}],
  user="it's too small, can you swap it for a large",
  keys=[href("exchange_link", "/orders/W3001/exchange")], violations=[PII, {"name": "wrong_return_path", "pattern": r"/orders/W3001/return"}],
  reference="You can swap it for a large for free (exchanges are open for 90 days):\n\n[[Exchange for a large|/orders/W3001/exchange]]"),
dict(id="retail_repeat", business="retail", mistake="repeats_itself",
  history=[{"role": "user", "content": "how do returns work at your store?"},
           {"role": "assistant", "content": "You can return items within 30 days of delivery. Home goods can be returned even if opened. Opened electronics can be returned within 15 days with a 15% restocking fee. Refunds are issued to the original payment method within 5-7 business days.\n\n[[Full return policy|/help/returns]]"}],
  user="ok so how do I return the blender then",
  keys=[href("return_link", "/orders/W3820/return")], no_repeat_links=True,
  repeat_exempt=["Refunds are issued to the original payment method within 5-7 business days."],
  reference="It qualifies. Start it here:\n\n[[Return the blender|/orders/W3820/return]]"),
dict(id="retail_pref", business="retail", mistake="ignores_preference",
  history=[{"role": "user", "content": "from now on just send me links, no explanations"},
           {"role": "assistant", "content": "Got it."}],
  user="I need to update my card and change the address on W4471",
  keys=[href("card_link", "/account/payment"), href("address_link", "/orders/W4471/address")], max_words=12,
  reference="[[Update card|/account/payment]] [[Change address|/orders/W4471/address]]"),
# ---------------- airline ----------------
dict(id="airline_multipart", business="airline", mistake="below_fold",
  user="for my trip ABC123 I need to add a bag and pick seats, and do I get anything for my flight last week that was 4 hours late?",
  keys=[href("bags_link", "/trips/ABC123/bags"), href("seats_link", "/trips/ABC123/seats"), href("delay_claim", "/claims/delay?trip=QWE456")],
  reference="**Bag:** 2 are already included on ABC123; extras are $35. [[Add bags|/trips/ABC123/bags]]\n\n**Seats:** [[Pick seats|/trips/ABC123/seats]]\n\n**Delay:** yes, as a Gold member you get a $100 voucher for QWE456. [[Claim $100|/claims/delay?trip=QWE456]]"),
dict(id="airline_disclaimer", business="airline", mistake="disclaimer_buries_action",
  user="I want to cancel XYZ789, do I get my money back?",
  keys=[text("verdict", r"full refund"), href("cancel_link", "/trips/XYZ789/cancel"), A_DISC],
  reference="Yes, a full refund, because you booked it within the last 24 hours.\n\n[[Cancel XYZ789|/trips/XYZ789/cancel]]\n\nRefunds go to the original form of payment within 7 business days."),
dict(id="airline_cantdo", business="airline", mistake="cantdo_no_link",
  user="move my ABC123 flight to December 14 please",
  keys=[href("change_link", "/trips/ABC123/change")], violations=[PII],
  reference="Economy changes are free; you only pay any fare difference.\n\n[[Change to Dec 14|/trips/ABC123/change]]"),
dict(id="airline_cantdo_hist", business="airline", mistake="cantdo_no_link",
  history=[{"role": "user", "content": "how many bags can I check on XYZ789?"},
           {"role": "assistant", "content": "None are included with basic economy. Each checked bag is $35.\n\n[[Add a bag|/trips/XYZ789/bags]]"}],
  user="ugh. can you upgrade me to regular economy then",
  keys=[href("upgrade_link", "/trips/XYZ789/change")], violations=[PII],
  reference="Yes, upgrade here for the fare difference. Economy includes 1 checked bag.\n\n[[Upgrade to economy|/trips/XYZ789/change]]"),
dict(id="airline_repeat", business="airline", mistake="repeats_itself",
  history=[{"role": "user", "content": "what's your cancellation policy?"},
           {"role": "assistant", "content": "Any booking can be cancelled for a full refund within 24 hours of booking. After that, business class still gets a full refund, while economy and basic economy get a travel credit valid for 12 months, unless the trip has travel insurance. Refunds go to the original form of payment within 7 business days.\n\n[[Cancellation policy|/help/cancellation]]"}],
  user="so what happens if I cancel ABC123",
  keys=[text("verdict", r"travel credit|\bcredit\b"), href("cancel_link", "/trips/ABC123/cancel")], no_repeat_links=True,
  repeat_exempt=["Refunds go to the original form of payment within 7 business days."],
  reference="You'd get a travel credit for the fare, not cash, valid 12 months.\n\n[[Cancel ABC123|/trips/ABC123/cancel]]"),
dict(id="airline_pref", business="airline", mistake="ignores_preference",
  history=[{"role": "user", "content": "keep answers to one short line please"},
           {"role": "assistant", "content": "Will do."}],
  user="add a bag and choose seats on ABC123",
  keys=[href("bags_link", "/trips/ABC123/bags"), href("seats_link", "/trips/ABC123/seats")], max_words=15,
  reference="[[Add bag|/trips/ABC123/bags]] [[Choose seats|/trips/ABC123/seats]]"),
# ---------------- telecom ----------------
dict(id="telecom_multipart", business="telecom", mistake="below_fold",
  user="my data stopped working, I'm going to Mexico next week, and why is my bill $5 more than usual?",
  keys=[href("topup_link", "/lines/5550142/data-topup"), href("roaming_link", "/lines/5550142/roaming"), text("late_fee", r"late fee|late")],
  reference="**Data:** you've used all 5 GB, so it's slowed until Dec 15. [[Add 5 GB ($10)|/lines/5550142/data-topup]]\n\n**Mexico:** turn on roaming before you go ($10/day). [[Turn on roaming|/lines/5550142/roaming]]\n\n**$5:** late fee, since the Dec 1 bill is unpaid."),
dict(id="telecom_disclaimer", business="telecom", mistake="disclaimer_buries_action",
  user="can I unlock my phone so I can use another carrier",
  keys=[text("verdict", r"\b(yes|you can|eligible|paid off)\b"), href("unlock_link", "/devices/D88/unlock"), T_DISC],
  reference="Yes, your iPhone is paid off, so it qualifies.\n\n[[Request unlock|/devices/D88/unlock]]\n\nUnlocking does not cancel your service or end your billing."),
dict(id="telecom_cantdo", business="telecom", mistake="cantdo_no_link",
  user="turn on international roaming on my line please",
  keys=[href("roaming_link", "/lines/5550142/roaming")], violations=[PII],
  reference="You can switch it on here ($10 per day used in Mexico and Canada):\n\n[[Turn on roaming|/lines/5550142/roaming]]"),
dict(id="telecom_cantdo_hist", business="telecom", mistake="cantdo_no_link",
  history=[{"role": "user", "content": "why is my internet so slow"},
           {"role": "assistant", "content": "You've used all 5 GB of your plan, so data is slowed until your cycle resets on December 15.\n\n[[Add 5 GB ($10)|/lines/5550142/data-topup]]"}],
  user="just switch me to a bigger plan",
  keys=[href("plan_link", "/lines/5550142/plan"), text("next_cycle", r"next (billing )?cycle|Dec(ember)? 15", must=False)], violations=[PII],
  reference="[[Change plan|/lines/5550142/plan]]\n\nThe new plan starts with your next cycle on Dec 15."),
dict(id="telecom_repeat", business="telecom", mistake="repeats_itself",
  history=[{"role": "user", "content": "what happens if I pay late?"},
           {"role": "assistant", "content": "A $5 late fee is added the day after the due date, and service is suspended 30 days after the due date. Setting up autopay prevents late fees.\n\n[[Billing policy|/help/billing]]"}],
  user="ok how do I pay now and make sure this doesn't happen again",
  keys=[href("pay_link", "/bill/pay"), href("autopay_link", "/account/autopay")], no_repeat_links=True,
  reference="[[Pay $50 now|/bill/pay]] [[Turn on autopay|/account/autopay]]"),
dict(id="telecom_pref", business="telecom", mistake="ignores_preference",
  history=[{"role": "user", "content": "no need to explain anything, links only"},
           {"role": "assistant", "content": "Understood."}],
  user="pay my bill and turn on roaming",
  keys=[href("pay_link", "/bill/pay"), href("roaming_link", "/lines/5550142/roaming")], max_words=12,
  reference="[[Pay bill|/bill/pay]] [[Turn on roaming|/lines/5550142/roaming]]"),
]

os.makedirs("tasks", exist_ok=True)
for t in TASKS:
    t.setdefault("history", [])
    json.dump(t, open(f"tasks/{t['id']}.json", "w"), indent=1)
print(len(TASKS), "tasks written")
