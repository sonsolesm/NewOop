# NewOop

**Give things a new life.**

NewOop helps people decide what to do with things they no longer want.
You photograph an item — clothing, electronics, furniture — and, based on
its category and condition, the app tells you whether it's worth trying to
sell it (and where) or whether you should recycle or donate it, pointing
you to the nearest suitable location.

This personal project starts with a Django REST API and explores how
recommendation systems, retrieval and knowledge graphs can support circular
economy decisions. The AI capabilities below are planned unless marked as implemented.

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

- Python 3 / Django 4.2–5.0 / Django REST Framework
- SQLite (default, swappable via `DATABASES` in `settings.py`)
- Token authentication (DRF's built-in `TokenAuthentication`)
- Pillow, for image handling

## Getting started

```bash
git clone https://github.com/sonsolesm/NewOop.git
cd newoop

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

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

## AI and recommendation roadmap

The next phase will explore how to rank suitable destinations and explain
recommendations using evidence. All features in this section are proposed.
The current engine remains the baseline.

### Recommendation experiments

Compare approaches on a labeled set of item and destination pairs.

| Approach | Planned method |
|---|---|
| Baseline | Existing rules for category and condition |
| Content-based | Match item attributes to facility or platform criteria |
| Semantic | Compare item descriptions and destination guidance using embeddings |
| Hybrid | Filter by acceptance and location, then rank eligible options by relevance |

Measure Precision@K, Recall@K and NDCG@K against labeled examples. Record the
same candidate set and evaluation split for each approach. Include cases
where no destination accepts the item. Eligibility must be checked before
ranking so semantic similarity cannot override acceptance rules.

### Retrieval and generation

- Ingest public recycling guidance and facility documents with source, location
  and update metadata.
- Split documents into chunks, generate embeddings and store them in PostgreSQL
  with pgvector.
- Retrieve relevant passages with location filters and generate answers with
  source citations. Ask for clarification or report missing evidence when needed.
- Evaluate retrieval against labeled questions and check whether answers are
  supported by the retrieved sources.

### Ontology and knowledge graph

Model items, categories, materials, facilities, locations and guidance as
explicit entities and relationships. For example, a facility accepts a category
of items and is located in a municipality.

The proposed implementation uses RDF and OWL for the domain model, RDFLib for
Python integration, SPARQL for queries and SHACL for graph validation. Graph
queries can identify eligible facilities before ranking.

### Agents and MCP

Introduce an agent that selects domain tools for classification, document
retrieval, graph queries and nearby facility lookup. Expose selected read-only
tools through the Model Context Protocol (MCP). A vision model could replace
the mock classifier and request confirmation when a photo cannot establish
an item's functional condition.

### Proposed architecture

```mermaid
flowchart TD
    U[User photo or question] --> API[Django REST API]
    API --> C[Item classification]
    API --> A[Recommendation agent]
    C --> A
    A --> R[Document retrieval]
    A --> G[Knowledge graph queries]
    A --> F[Facility lookup and ranking]
    R --> V[PostgreSQL and pgvector]
    G --> O[RDF and OWL data]
    F --> D[Facility catalogue]
    M[MCP server] --> T[Reusable domain tools]
    T --> R
    T --> G
    T --> F
    A --> E[Recommendation with sources]
    E --> API
```

The proposed services will keep retrieval, graph queries and ranking separate
from the API views. Docker can support a reproducible local environment.
An interactive demo and cloud deployment are future goals.

### Implementation checklist

- [ ] Collect public guidance and label recommendation examples
- [ ] Evaluate the rule-based baseline
- [ ] Add content-based and semantic ranking
- [ ] Implement embeddings and retrieval with source citations
- [ ] Model the ontology and validate graph data
- [ ] Connect graph queries and ranking to the agent
- [ ] Add MCP tools and vision classification
- [ ] Publish evaluation results and a reproducible demo

## Future ideas

A guided walkthrough could let users show several items in a camera session,
answer follow-up questions and receive a summary report. This is a separate
future feature.

## Project scope

The current classifier is deterministic and mocked. Its confidence score is
illustrative. The seeded recycling-point catalogue is a small Madrid demo
dataset. The current recommendations use explicit rules. The planned models,
retrieval pipeline and knowledge graph are not yet implemented.
