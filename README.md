# CampusMix · Independent student food-combo prototype
Responsive, Swiggy-inspired visual design with genuine Python HTTP APIs. This is an **independent educational competition prototype**, not an official Swiggy product. No credentials, live Swiggy integration, orders or payments.

## Run
Python 3.10+ (standard library only). From this directory:
```sh
python app.py
# open http://127.0.0.1:8080
python -m unittest -v
```
Environment variable PORT overrides port 8080.

## What works
- `POST /api/combos`: validate selected mood, time of day, hard budget (including demo fees), deadline, dietary preferences and rescue opt-in. Enumerate mains + sides from the SAME merchant, rank by mood score, price and ETA. Do not silently relax constraints.
- `POST /api/confirm`: server-generated five-minute quote and option ID; rechecks feasibility and rescue expiry, idempotently records a simulated choice. Never places an order.
- Rescue fixture filters require sealed original pack, custody and temperature eligibility, radius (demo limit 3 km), merchant opt-in, unrelated recipient, matching meal and deadline, unexpired arrival. Rescue inventory is simulated and is never repacked or combined with other food.
- Mood is explicitly self-selected; no mental-health inference or sensitive profiling. All data are synthetic, held in-process. No local survey/market validation or actual food safety claimed.
- Checkout would require live price, inventory, taxes, fees, merchant and dispatch checks. The backend does not implement live reservations, food-safety inspections, seller settlement, or payment.

## Research and prior art
- [Swiggy WhatToEat](https://blog.swiggy.com/news/swiggys-industry-first-whattoeat-feature-helps-users-order-food-attuned-to-their-moods-and-cravings/) already supports mood-based discovery.
- [Swiggy 99 Store](https://www.swiggy.com/corporate/press-release/swiggy-introduces-99-store-leads-the-way-in-affordable-market-expansion-with-dishes-at-flat-%E2%82%B999-free-delivery-across-175-cities-in-india/) addresses affordable dishes.
- [Eternal FY26 ESG factsheet](https://b.zmtcdn.com/investor-relations/esgfactsheetfy2026_Eternal.pdf) documents Zomato Food Rescue.
- [Swiggy Food MCP documentation](https://mcp.swiggy.com/builders/docs/reference/food/) is the proposed future route for discovery and final price verification (not connected). Rescue eligibility would require a separate supply-side workflow, not an existing MCP capability.
- [Manipal university food-choice study](https://researcher.manipal.edu/en/publications/conceptualizing-university-students-food-choices-based-on-theory-/) motivates taste, cost and academic-time constraints.
The proposed differentiation is dynamic same-merchant multi-item combo composition subject to hard all-in constraints, plus safe optional intact rescue inventory — not a claim that mood discovery or rescue themselves are novel. Keep repo private unless contest permits public showcase.

Hero image is AI-generated illustrative food photography, not a real restaurant listing.

## Vercel deployment
The repository includes Vercel Python functions at `api/combos.py`, `api/confirm.py` and `api/health.py`. The original frontend and images are unchanged. The cloud confirmation uses an untrusted, self-contained demo quote revalidated against fixture inventory and a five-minute advisory expiration; it is not an authenticated reservation or payment token. Production would require signed credentials, verified live inventory and a durable order store. No real checkout is performed.

## Campus ecosystem extensions
- Combo Studio: mood/time/budget optimization with optional sealed rescue offers.
- Student Reels: opt-in video review prototype with a transparent moderation review step. Respectful critical reviews are allowed; no reward for positive opinions. Real shared video storage, ASR/multimodal AI moderation and consent/takedown enforcement are future work.
- Hostel Hub: mock student-only rewards and opt-in zone/time batching. Each order remains separately labeled and sealed; no mixing of parcels or real money/checkout. Production requires campus/rider/merchant approvals and real routing economics.

## CampusMix V2 experience
- Glass navigation, responsive home, campus chooser, search and filterable server-generated combo cards, a four-step combo wizard and itemized demo bag.
- Student Reels: vertical local-only video feed with replay, likes and consented uploads; only supplied text is checked, not the video or audio.
- Hostel Hub: opt-in demo batch, individually sealed parcel labels and transparent fee and distance examples; animated confirmation/tracking is simulated.
- Campus Arcade: free playable trivia, memory matching, budget challenge and daily missions with local-only points, streaks and badge progress; no purchases, prizes or real discounts.
- All prices, restaurant data, delivery windows and rewards remain illustrative. The prototype never places real orders.
