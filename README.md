# Twiggy AI - Your Personal AI Food Companion

Twiggy AI is an AI-powered food discovery and ordering demo built for India AI Open, Round 2.

It helps customers discover food using natural-language requests, apply dietary and budget preferences, manage a shopping cart, and place demo orders.

## Features

- **Natural-language food discovery:** Describe what you want in everyday language.
- **Dietary preferences:** Filter vegetarian, non-vegetarian, egg and Jain-friendly dishes.
- **Food preferences:** Apply budget, spice-level and recorded allergen filters.
- **Restaurant discovery:** Search restaurants by city and availability.
- **MCP integration:** Exposes restaurant and food search tools through a Model Context Protocol server.
- **Shopping cart:** Add dishes, update quantities and remove items.
- **Order management:** Create, confirm and cancel orders.
- **Delivery estimation:** Estimate preparation and travel time using restaurant and customer coordinates.
- **Automated tests:** API, cart, order and delivery tests using pytest.

## Technology Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Model Context Protocol (MCP)
- HTML, CSS and JavaScript
- Pytest and HTTPX

## Project Structure

```text
twiggy-ai/
â”œâ”€â”€ agent/
â”‚   â””â”€â”€ genie.py
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ models/
â”‚   â”œâ”€â”€ routers/
â”‚   â”œâ”€â”€ services/
â”‚   â”œâ”€â”€ database.py
â”‚   â”œâ”€â”€ import_data.py
â”‚   â””â”€â”€ main.py
â”œâ”€â”€ data/
â”‚   â””â”€â”€ raw/
â”‚       â””â”€â”€ twiggy_genie_v1/
â”œâ”€â”€ frontend/
â”‚   â””â”€â”€ index.html
â”œâ”€â”€ mcp_server/
â”‚   â”œâ”€â”€ client.py
â”‚   â””â”€â”€ server.py
â”œâ”€â”€ tests/
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

## Dataset

The supplied Twiggy Genie v1 dataset contains:

- 120 restaurants across six Indian cities.
- 3,000 food dishes.
- 40 sample user intents.

Cities include Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune.

The dataset files are stored in:

```text
data/raw/twiggy_genie_v1/
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/nisha182271/twiggy-ai.git
cd twiggy-ai
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Database Setup

Import the supplied restaurant and dish dataset:

```powershell
python -m backend.import_data
```

This validates the dataset, creates the database tables and imports restaurant and food records.

The SQLite database is generated locally and is not committed to the repository.

## Run the Backend

Start the FastAPI application:

```powershell
python -m uvicorn backend.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## Run the Frontend

Open a second PowerShell terminal, activate the virtual environment if needed, and run:

```powershell
python -m http.server 5500 --directory frontend
```

Open:

```text
http://localhost:5500
```

Keep both the backend and frontend servers running while using the application.

## MCP Server

Run the MCP server using:

```powershell
python -m mcp_server.server
```

The server uses standard input/output transport and provides these tools:

- `search_restaurants`
- `search_food`

The AI agent uses the MCP client to call the available search tools.

## Run Automated Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

The project currently has 19 passing automated tests covering:

- API health and catalog endpoints.
- Cart operations.
- Delivery estimation.
- Order creation, confirmation, cancellation and history.

## Main API Endpoints

| Feature | Endpoint |
|---|---|
| Health | `GET /health` |
| Restaurant catalog | `GET /catalog/restaurants` |
| Food search | `GET /catalog/foods/search` |
| Food recommendations | `GET /catalog/foods/recommend` |
| AI chat | `POST /chat/` |
| View cart | `GET /cart/{session_id}` |
| Add cart item | `POST /cart/{session_id}/items` |
| Create order | `POST /orders/{session_id}` |
| Confirm order | `POST /orders/{order_id}/confirm` |
| Order history | `GET /orders/{session_id}/history` |
| Delivery estimate | `POST /delivery/estimate` |

## Demo Customer Journey

1. Enter a natural-language food request.
2. Receive recommendations matching the requested preferences.
3. Add dishes to the shopping cart.
4. Change quantities or remove dishes.
5. Proceed to checkout.
6. Confirm the demo order.
7. View the order confirmation.

## Current Limitations

- Uses a supplied sample dataset rather than live restaurant inventory.
- Checkout is a demonstration; no real payment is collected.
- Delivery estimates are approximate and use straight-line distance and an assumed average speed.
- Allergen filtering relies on the dataset's recorded allergen information. Missing allergen information does not establish that a dish is allergen-free.
- The current demo uses session IDs rather than a production customer authentication system.

## Project Goal

Twiggy AI demonstrates how conversational AI, structured food data, MCP tools and backend commerce workflows can work together to create a personalized food discovery and ordering experience.
