Twiggy Genie – System Architecture

1. Overview

Twiggy Genie is an AI-powered food ordering application. It uses a conversational web interface connected to food-ordering tools through the Model Context Protocol (MCP).

2. Main Components

A. Commerce API

Built using FastAPI. It manages restaurant, menu, cart, and order-related data.

B. MCP Server

Exposes eight tools through a Streamable HTTP MCP endpoint:

1. "search_restaurants"
2. "get_menu"
3. "add_to_cart"
4. "view_cart"
5. "preview_order"
6. "place_order"
7. "track_order"
8. "cancel_order"

C. Genie Web Application

Provides the chat interface where users can search for food, manage their cart, preview orders, and request order actions.

D. Database

SQLite and SQLAlchemy are used for data storage and database operations.

3. Order Flow

1. User searches for restaurants.
2. User selects a restaurant and views its menu.
3. User adds dishes to the cart.
4. User previews the order and checks the total.
5. User confirms the order.
6. Orders above ₹2,000 require additional confirmation.
7. User can track or cancel an order.

4. Security and Validation

- MCP requests use bearer-token authentication.
- Cart and order operations are associated with the authenticated user.
- Dietary preferences and allergen restrictions are checked when adding dishes.
- Order placement requires a valid preview confirmation.

5. Technology Stack

Python, FastAPI, MCP, SQLite, SQLAlchemy, Uvicorn, HTML, CSS, JavaScript, Jinja2, and HTTPX.

6. Deployment

The application is deployed on Render.

Live application: https://twiggy-genie-imdq.onrender.com/app

MCP endpoint: https://twiggy-genie-imdq.onrender.com/mcp