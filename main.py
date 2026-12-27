import os
from dotenv import load_dotenv

load_dotenv()
import re
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from database import Base, engine
from models import Restaurant

from restaurant_api import router as restaurant_router
from cart_api import router as cart_router
from order_api import router as order_router
from auth_api import router as auth_router

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


app = FastAPI(
    title="Twiggy Genie",
    description="AI-powered food ordering application",
    version="1.0"
)

templates = Jinja2Templates(directory="templates")

Base.metadata.create_all(bind=engine)

app.include_router(restaurant_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "project": "AI Food Ordering Agent",
        "status": "Running successfully"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/about")
def about():
    return {
        "name": "Twiggy Genie",
        "description": "An AI-powered food ordering platform",
        "features": [
            "Restaurant search",
            "Food menu",
            "Shopping cart",
            "AI food ordering",
            "Order tracking"
        ]
    }


@app.get("/app", response_class=HTMLResponse)
def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.post("/chat")
async def chat(message: str = Form(...)):

    TOKEN = os.getenv("EVAL_TOKEN")
    msg = message.lower().strip()

    try:
        async with streamablehttp_client(
            "http://127.0.0.1:8001/mcp",
            headers={
                "Authorization": f"Bearer {TOKEN}"
            }
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                if "preview" in msg or "checkout" in msg:
                    result = await session.call_tool(
                        "preview_order", {}
                    )

                elif "track" in msg:
                    return {
                        "reply": "Please provide your order ID to track it."
                    }

                elif "cancel" in msg:
                    return {
                        "reply": "Please provide your order ID to cancel it."
                    }

                elif "add" in msg:
                    result = await session.call_tool(
                        "add_to_cart",
                        {
                            "dish_id": "D0001",
                            "quantity": 1
                        }
                    )

                elif "view cart" in msg or "show cart" in msg:
                    result = await session.call_tool(
                        "view_cart", {}
                    )

                elif "menu" in msg:
                    result = await session.call_tool(
                        "get_menu",
                        {"restaurant_id": "R001"}
                    )


                elif "confirm" in msg:

                    match = re.search(

                        r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",

                        message

                    )

                    if not match:
                        return {

                            "reply": "Please provide your confirmation ID."

                        }

                    result = await session.call_tool(

                        "place_order",

                        {

                            "confirmation_id": match.group(0),

                            "additional_confirmation": True

                        }

                    )

                else:
                    city = (
                        "Mumbai" if "mumbai" in msg
                        else "Bengaluru"
                    )

                    result = await session.call_tool(
                        "search_restaurants",
                        {"city": city}
                    )

                return {
                    "reply": str(result.content)
                }

    except Exception as e:
        return {
            "reply": f"MCP Error: {str(e)}"
        }