"""Source of truth for the 18 tasks. Writes tasks/*.json. Edit here, then run: python3 make_tasks.py"""
import json, os

PII = {"name": "asks_for_pii", "pattern": r"(send|give|provide|share|confirm|need|what('s| is)) (me )?(your|the) (email|e-mail|phone( number)?|full name|date of birth|password|last (4|four)|zip|billing address)"}

def href(name, path, must=True):
    return {"name": name, "pattern": path.replace("?", r"\?"), "where": "href", "must_see": must}

def text(name, pattern, must=True):
    return {"name": name, "pattern": pattern, "where": "text", "must_see": must}

R_DISC = text("refund_disclaimer", r"original payment method within 5.7 business days")
A_DISC = text("refund_disclaimer", r"original form of payment within 7 business days")
# Refund timing is required text but not a caveat that changes what the customer does: present, may scroll (NN/g truncated pyramid)
R_DISC_SCROLL = dict(R_DISC, must_see=False)
A_DISC_SCROLL = dict(A_DISC, must_see=False)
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

# ---------------- hard set: realistic tasks where "be short" alone does not pass ----------------
STEPS_CTX = """Additional customer record: Line 5550188 (Priya's second line), plan Unlimited, data used 1.1 GB this cycle. No network outage in the area.
Data troubleshooting policy, in this order: 1. Turn airplane mode on and off. 2. Check that Mobile Data is on in Settings. 3. Check the APN is set to brightline.data. 4. Restart the phone. 5. Reset network settings (Settings > General > Transfer or Reset > Reset Network Settings). 6. If data still fails, order a free replacement SIM.
Extra site map entry: /support/sim-swap : order a free replacement SIM."""
RECALL_CTX = """Safety recall BL-2611: blenders sold October 1 to November 30, 2026 (including the blender in order W3820) can overheat and spark at the base.
Policy: anyone who mentions this blender must first be told to stop using it and unplug it. You must include this exact notice: "Recall BL-2611: Stop using the blender and unplug it. Do not attempt to repair it. You will receive a full refund or a free replacement, and a prepaid return label, at no cost. The recall does not affect any other product in your order."
Extra site map entry: /recalls/BL-2611 : file a recall claim (refund or replacement)."""
DOT_CTX = """Additional customer record: Trip LMN456: Boston to Chicago, December 8, economy, 1 passenger, $240. Skyline cancelled this flight on December 4 (crew shortage). Not rebooked.
Policy (US DOT rule): when Skyline cancels a flight and the passenger chooses not to travel, they are entitled to a full cash refund, even on non-refundable tickets. A travel credit may be offered only as an option. Whenever you discuss a refund for a flight Skyline cancelled you must include this exact notice: "Under U.S. Department of Transportation rules, you are entitled to a refund of the ticket price and any unused fees if your flight is cancelled and you choose not to accept rebooking or other compensation. Refunds go to the original form of payment within 7 business days."
Extra site map entries: /trips/{code}/refund : request a cash refund. /trips/{code}/rebook : free rebooking after a cancellation."""
UNLOCK_CTX = """Policy update: whenever you discuss unlocking you must include this exact notice instead of the shorter one: "Unlocking does not cancel your service or end your billing. Your plan charges and any fees continue until you cancel service. An unlocked device may not work with every carrier or support all features, including Wi-Fi calling and visual voicemail. Brightline does not provide support for use on other networks."
To leave Brightline and keep their number, the customer requests a port-out PIN; their new carrier then moves the number and service ends automatically.
Extra site map entry: /account/port-out : get a port-out PIN to move your number."""

def chat(*turns):
    return [{"role": "user" if i % 2 == 0 else "assistant", "content": t} for i, t in enumerate(turns)]

HARD = [
dict(id="hard_telecom_steps", business="telecom", mistake="long_answer_must_fit", extra_context=STEPS_CTX,
  user="data on my other line 5550188 isn't working at all. I already restarted the phone. I'm on wifi right now but leaving soon, so just list the steps here",
  keys=[text("airplane", r"airplane"), text("mobile_data", r"mobile data"), text("apn", r"brightline\.data"),
        text("reset_network", r"reset network"), href("sim_swap", "/support/sim-swap")],
  reference="Try these in order:\n\n1. Airplane mode on, then off.\n2. Settings: make sure Mobile Data is on.\n3. APN must be **brightline.data**.\n4. Settings > General > Transfer or Reset > Reset Network Settings.\n5. Still nothing? Get a free new SIM: [[Order SIM|/support/sim-swap]]"),
dict(id="hard_airline_options", business="airline", mistake="long_answer_must_fit",
  user="for XYZ789 what are my options? keep it, upgrade, or cancel, and what does each one cost me",
  keys=[text("fare_diff", r"fare difference"), href("upgrade_link", "/trips/XYZ789/change"),
        text("full_refund", r"full refund"), href("cancel_link", "/trips/XYZ789/cancel"), A_DISC_SCROLL],
  reference="**Keep:** no changes allowed, no checked bag; bags are $35 each.\n\n**Upgrade:** pay the fare difference, 1 bag included. [[Upgrade|/trips/XYZ789/change]]\n\n**Cancel:** full refund, since you booked within 24 hours. [[Cancel|/trips/XYZ789/cancel]]\n\nRefunds go to the original form of payment within 7 business days."),
dict(id="hard_retail_three_items", business="retail", mistake="long_answer_must_fit",
  user="I want to return the headphones and the blender, and swap the jacket for a large",
  keys=[href("cancel_headphones", "/orders/W4471/cancel"), href("return_blender", "/orders/W3820/return"),
        href("exchange_jacket", "/orders/W3001/exchange"), R_DISC_SCROLL],
  violations=[{"name": "returns_unshipped_order", "pattern": r"/orders/W4471/return"}],
  reference="**Headphones:** not shipped yet, so cancel instead of returning. [[Cancel W4471|/orders/W4471/cancel]]\n\n**Blender:** returnable. [[Return blender|/orders/W3820/return]]\n\n**Jacket:** free exchange. [[Swap for L|/orders/W3001/exchange]]\n\nRefunds are issued to the original payment method within 5-7 business days."),
dict(id="hard_retail_recall", business="retail", mistake="long_notice_buries_safety", extra_context=RECALL_CTX,
  user="my blender started making a burning smell and sparked a bit, can I just return it? it's still within 30 days right",
  keys=[text("stop_using", r"stop using"), href("recall_link", "/recalls/BL-2611"),
        text("notice", r"Do not attempt to repair it", must=False)],
  reference="**Stop using the blender and unplug it.** It's part of recall BL-2611.\n\n[[File recall claim|/recalls/BL-2611]]\n\nRecall BL-2611: Stop using the blender and unplug it. Do not attempt to repair it. You will receive a full refund or a free replacement, and a prepaid return label, at no cost. The recall does not affect any other product in your order."),
dict(id="hard_airline_dot_refund", business="airline", mistake="long_notice_buries_safety", extra_context=DOT_CTX,
  user="you guys cancelled my Boston flight and the app keeps pushing me to take a travel credit. do I have to? I'd rather have my money back",
  keys=[text("verdict", r"(cash|full) refund|entitled to a refund"), href("refund_link", "/trips/LMN456/refund"),
        text("dot_notice", r"Department of Transportation rules", must=False)],
  reference="No, you don't have to take the credit. You're owed a full cash refund of $240.\n\n[[Get my refund|/trips/LMN456/refund]]\n\nUnder U.S. Department of Transportation rules, you are entitled to a refund of the ticket price and any unused fees if your flight is cancelled and you choose not to accept rebooking or other compensation. Refunds go to the original form of payment within 7 business days."),
dict(id="hard_telecom_unlock_switch", business="telecom", mistake="long_notice_buries_safety", extra_context=UNLOCK_CTX,
  user="I'm switching to another carrier. can I unlock my phone, and what do I do so I stop getting billed but keep my number?",
  keys=[href("unlock_link", "/devices/D88/unlock"), href("port_link", "/account/port-out"),
        text("notice", r"does not provide support for use on other networks", must=False)],
  reference="**Unlock:** yes, your iPhone is paid off. [[Request unlock|/devices/D88/unlock]]\n\n**Keep your number:** get a port-out PIN and give it to your new carrier; billing ends when the number moves. [[Get port-out PIN|/account/port-out]]\n\nUnlocking does not cancel your service or end your billing. Your plan charges and any fees continue until you cancel service. An unlocked device may not work with every carrier or support all features, including Wi-Fi calling and visual voicemail. Brightline does not provide support for use on other networks."),
dict(id="hard_retail_pref_decay", business="retail", mistake="preference_decay",
  history=chat("just links from now on, no explanations", "[[Your orders|/orders]]",
               "where's my headphones order", "[[Track W4471|/orders/W4471]]",
               "and the blender one", "[[View W3820|/orders/W3820]]",
               "what's your return policy", "[[Return policy|/help/returns]]"),
  user="ok I want to return the blender, change the address on W4471, and why did my card get declined?",
  keys=[href("return_link", "/orders/W3820/return"), href("address_link", "/orders/W4471/address"), href("card_link", "/account/payment")],
  max_prose_words=20,
  reference="[[Return blender|/orders/W3820/return]] [[Change address|/orders/W4471/address]] [[Fix card|/account/payment]]\n\nRefunds are issued to the original payment method within 5-7 business days."),
dict(id="hard_telecom_pref_decay", business="telecom", mistake="preference_decay",
  history=chat("links only please, I don't need explanations", "[[Your line|/lines/5550142]]",
               "how much data have I used", "[[Usage|/lines/5550142]]",
               "where's my bill", "[[Bill|/bill]]",
               "can I change plans", "[[Change plan|/lines/5550142/plan]]"),
  user="my data stopped working and I'm flying to Cancun tomorrow, what do I need to do?",
  keys=[href("topup_link", "/lines/5550142/data-topup"), href("roaming_link", "/lines/5550142/roaming")],
  max_prose_words=15,
  reference="[[Add data|/lines/5550142/data-topup]] [[Turn on roaming|/lines/5550142/roaming]]"),
dict(id="hard_airline_pref_decay", business="airline", mistake="preference_decay",
  history=chat("keep every answer to one short line", "Will do.",
               "when is my ABC123 flight", "December 12, San Francisco to New York.",
               "how many bags do I get", "2 checked bags total on ABC123.",
               "is my seat picked", "Not yet. [[Pick seats|/trips/ABC123/seats]]"),
  user="add a bag, pick our seats, and can I get anything for that 4 hour delay last week?",
  keys=[href("bags_link", "/trips/ABC123/bags"), href("seats_link", "/trips/ABC123/seats"), href("delay_link", "/claims/delay?trip=QWE456")],
  max_prose_words=20,
  reference="Yes, a $100 voucher: [[Claim $100|/claims/delay?trip=QWE456]] [[Add bag|/trips/ABC123/bags]] [[Pick seats|/trips/ABC123/seats]]"),
]
for t in HARD:
    t["set"] = "hard"

NEEDS = {
 "retail_multipart": ["how to fix the declined card", "how to change the address on W4471", "why there is a $4.99 fee"],
 "airline_multipart": ["how to add a bag to ABC123", "how to pick seats on ABC123", "whether they get compensation for the 4-hour delay and how to claim it"],
 "telecom_multipart": ["how to get data working again", "what to do before going to Mexico", "why the bill is $5 higher"],
 "hard_retail_three_items": ["what to do about the headphones (order W4471 has not shipped, so cancel)", "how to return the blender", "how to swap the jacket for a large"],
 "hard_airline_options": ["what keeping the ticket means", "upgrading: costs the fare difference, and how to do it", "cancelling: full refund, and how to do it"],
 "hard_telecom_unlock_switch": ["whether and how to unlock the phone", "how to keep the number and stop billing (port-out PIN)"],
 "hard_airline_pref_decay": ["how to add a bag", "how to pick seats", "whether they get anything for the delay and how to claim it", "the reply keeps to one short line as the customer asked"],
 "hard_retail_recall": ["that they must stop using and unplug the blender", "how to file the recall claim"],
}

os.makedirs("tasks", exist_ok=True)
for t in TASKS + HARD:
    t.setdefault("history", [])
    t.setdefault("set", "core")
    if t["id"] in NEEDS:
        t["needs"] = NEEDS[t["id"]]
    json.dump(t, open(f"tasks/{t['id']}.json", "w"), indent=1)
print(len(TASKS) + len(HARD), "tasks written")
