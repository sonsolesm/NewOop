# EcoSnap

EcoSnap helps people decide what to do with things they no longer want.
You photograph an item — clothing, electronics, furniture — and, based on
its category and condition, the app tells you whether it's worth trying to
sell it (and where) or whether you should recycle or donate it, pointing
you to the nearest suitable location.

This is a personal backend project built to practice Django REST API
design, clean service boundaries and automated testing.

## What it does

1. **Register / log in** and get an auth token.
2. **Upload a photo of an item.** The app classifies it into a category
   (clothing / electronics / furniture / other) and a condition (good /
   fair / poor).
3. **Get a recommendation:**
   - *Good condition* → suggested second-hand platforms for that category
     (e.g. Vinted for clothing, Back Market / Wallapop for electronics).
   - *Fair condition* → sell at a lower price, or donate.
   - *Poor condition* → recycle, with the nearest matching recycling point
     and the distance to it.

## Architecture notes

The project is split into three small Django apps, each with one job:

- **`accounts`** — registration and token-based login.
- **`items`** — the `Item` model and the photo classification step.
- **`recommendations`** — the recycling-point catalogue, distance
  calculation, and the sell/donate/recycle decision engine.

Two design choices worth calling out:

- **Photo classification is mocked, behind one function.**
  `items/classification.py` exposes a single `classify_photo()` function
  that currently derives a deterministic (but fake) result from the
  photo's content. Swapping this for a real call to a vision-capable model
  (an LLM vision API, for example) is meant to be a change to that one
  file only — nothing else in the app depends on how classification is
  implemented.
- **The recommendation engine is rule-based, not a trained model.**
  For a decision space this small and well understood (3 conditions × 4
  categories), explicit rules in `recommendations/engine.py` are easier to
  test, explain and adjust than a black-box classifier would be.

## Tech stack

- Python 3 / Django 5 / Django REST Framework
- SQLite (default, swappable via `DATABASES` in `settings.py`)
- Token authentication (DRF's built-in `TokenAuthentication`)
- Pillow, for image handling

## Getting started

```bash
git clone <this-repo-url>
cd ecosnap

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate
python manage.py seed_recycling_points   # loads a small demo dataset for Madrid
python manage.py createsuperuser         # optional, for /admin/

python manage.py runserver
```

Run the test suite:

```bash
python manage.py test
```

## API overview

| Method | Endpoint                              | Description                                   |
|--------|----------------------------------------|------------------------------------------------|
| POST   | `/api/auth/register/`                 | Create a user, returns an auth token           |
| POST   | `/api/auth/login/`                    | Log in, returns an auth token                  |
| POST   | `/api/items/`                         | Upload a photo; auto-classifies the item       |
| GET    | `/api/items/`                         | List your own items                            |
| GET    | `/api/items/{id}/`                    | Retrieve one item                              |
| GET    | `/api/items/{id}/recommendation/`     | Get a sell/donate/recycle recommendation       |
| GET    | `/api/recycling-points/`              | List recycling/donation points                 |

Authenticated requests need the header:
`Authorization: Token <token-from-login-or-register>`

The recommendation endpoint accepts optional `lat` / `lon` query
parameters to find the nearest recycling point when the item is in poor
condition, e.g.:

```
GET /api/items/3/recommendation/?lat=40.42&lon=-3.70
```

## What's next

- Replace the mock classifier with a real vision-model call (an LLM vision
  API is a natural fit, given the interface is already isolated).
- Real recycling-point data (e.g. Madrid's official open data on "puntos
  limpios") instead of the small illustrative seed set used here.
- A guided "walkthrough" mode: a live, camera-based session where the app
  asks questions as you show it items and produces a summary report at
  the end — planned as a separate, larger feature once the core flow above
  is solid.

## Notes on scope

This was built as a focused, honest demo of backend fundamentals (models,
REST API, auth, service layering, tests) rather than a finished product —
the classification step and the recycling-point dataset are both
explicitly mocked / illustrative, as documented above.
