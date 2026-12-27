Twiggy Genie – AI-Powered Food Ordering Agent

Twiggy Genie is an AI-powered food ordering application that connects a conversational interface with restaurant and food-ordering tools using the Model Context Protocol (MCP).

Live Links

- Live Demo: https://twiggy-genie-imdq.onrender.com/app
- API Documentation: https://twiggy-genie-imdq.onrender.com/docs
- GitHub: https://github.com/Gourav9110/TwiggyGenie

Features

- Search restaurants by city.
- Retrieve restaurant menus.
- Add dishes to cart.
- View cart and calculate totals.
- Preview orders before placing them.
- Confirmation-based order placement.
- Additional confirmation for orders above ₹2,000.
- Bearer-token authentication for MCP requests.
- Dietary preference and allergen validation.
- Order tracking and cancellation tools.

Technologies

- Python
- FastAPI
- Model Context Protocol (MCP)
- SQLite
- SQLAlchemy
- Uvicorn
- HTML, CSS and JavaScript
- Jinja2
- HTTPX

Architecture

The project contains three main components:

1. Commerce API: Handles restaurant, menu, cart, authentication and order operations.
2. MCP Server: Exposes food-ordering functionality through eight MCP tools.
3. Genie Web Application: Provides a chat interface for interacting with food-ordering tools.

MCP Tools

1. "search_restaurants"
2. "get_menu"
3. "add_to_cart"
4. "view_cart"
5. "preview_order"
6. "place_order"
7. "track_order"
8. "cancel_order"

Local Setup

1. Clone the repository

git clone https://github.com/Gourav9110/TwiggyGenie.git
cd TwiggyGenie

2. Create a virtual environment

python -m venv .venv

3. Activate the environment (Windows)

.venv\Scripts\activate

4. Install dependencies

pip install -r requirements.txt

5. Configure environment variables

Create a ".env" file with your own configuration:

EVAL_TOKEN=your_evaluation_token
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///./twiggy_genie.db

Never upload real tokens or secrets to GitHub.

6. Run the application

Start the FastAPI application:

python -m uvicorn main:app --reload --port 8000

Start the MCP server in a separate terminal:

python mcp_server.py

Open http://127.0.0.1:8000/app

Deployment

Deployed using Render.

Live application: https://twiggy-genie-imdq.onrender.com

AI Usage

AI assistance was used for development guidance, debugging, MCP integration, documentation and deployment support.

Developer

Gourav Singh Choudhary

GitHub: https://github.com/Gourav9110

Project Status

The application and chat interface are deployed. Full end-to-end MCP ordering functionality on the public deployment remains to be verified.