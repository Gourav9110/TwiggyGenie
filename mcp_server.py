from mcp.server.fastmcp import FastMCP
from database import SessionLocal
from models import Restaurant, Dish, CartItem, Order, User

import uuid
from contextvars import ContextVar
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


current_user_id = ContextVar("current_user_id", default=None)


# ---------------- AUTHENTICATION ----------------

class AuthMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):

        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                {"error": "Bearer token required"},
                status_code=401
            )

        token = auth_header.replace("Bearer ", "", 1)

        db = SessionLocal()

        try:
            user = db.query(User).filter(
                User.id == token
            ).first()

            if not user:
                return JSONResponse(
                    {"error": "Invalid token"},
                    status_code=401
                )

            context_token = current_user_id.set(user.id)

            try:
                response = await call_next(request)
                return response
            finally:
                current_user_id.reset(context_token)

        finally:
            db.close()


# ---------------- MCP SERVER ----------------

mcp = FastMCP(
    "Twiggy Genie",
    host="0.0.0.0",
    port=8001
)


# ---------------- TOOL 1: SEARCH RESTAURANTS ----------------

@mcp.tool()
def search_restaurants(city: str):
    """Search restaurants by city."""

    db = SessionLocal()

    try:
        restaurants = db.query(Restaurant).filter(
            Restaurant.city.ilike(f"%{city}%")
        ).all()

        return [
            {
                "id": r.id,
                "name": r.name,
                "city": r.city,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "is_open": r.is_open
            }
            for r in restaurants
        ]

    finally:
        db.close()


# ---------------- TOOL 2: GET MENU ----------------

@mcp.tool()
def get_menu(restaurant_id: str):
    """Get restaurant menu."""

    db = SessionLocal()

    try:
        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).all()

        return [
            {
                "id": d.id,
                "name": d.name,
                "price": d.price,
                "veg_type": d.veg_type,
                "rating": d.rating
            }
            for d in dishes
        ]

    finally:
        db.close()


# ---------------- TOOL 3: ADD TO CART ----------------

@mcp.tool()
def add_to_cart(dish_id: str, quantity: int = 1):
    """Add food after diet and allergen checks."""

    user_id = current_user_id.get()

    if not user_id:
        return {"error": "Authentication required"}

    if quantity < 1:
        return {"error": "Quantity must be at least 1"}

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {"error": "User not found"}

        dish = db.query(Dish).filter(
            Dish.id == dish_id
        ).first()

        if not dish:
            return {"error": "Dish not found"}

        diet = (user.diet or "").lower()
        veg_type = (dish.veg_type or "").lower()

        if diet == "veg" and (
            "non" in veg_type or "egg" in veg_type
        ):
            return {
                "error": "Dish is not suitable for vegetarian diet"
            }

        if diet == "eggetarian" and "non" in veg_type:
            return {
                "error": "Dish is not suitable for eggetarian diet"
            }

        if diet == "jain" and not dish.jain_friendly:
            return {
                "error": "Dish is not Jain-friendly"
            }

        user_allergens = {
            a.strip().lower()
            for a in (user.allergens or "").split(",")
            if a.strip()
        }

        dish_allergens = {
            a.strip().lower()
            for a in (dish.allergens or "").split(",")
            if a.strip()
        }

        matched = user_allergens.intersection(dish_allergens)

        if matched:
            return {
                "error": "Dish contains restricted allergens",
                "allergens": list(matched)
            }

        item = db.query(CartItem).filter(
            CartItem.user_id == user_id,
            CartItem.dish_id == dish_id
        ).first()

        if item:
            item.quantity += quantity
        else:
            db.add(CartItem(
                user_id=user_id,
                dish_id=dish_id,
                quantity=quantity
            ))

        db.commit()

        return {
            "message": "Food added to cart successfully",
            "dish": dish.name,
            "quantity": quantity
        }

    finally:
        db.close()


# ---------------- TOOL 4: VIEW CART ----------------

@mcp.tool()
def view_cart():
    """View authenticated user's cart."""

    user_id = current_user_id.get()

    if not user_id:
        return {"error": "Authentication required"}

    db = SessionLocal()

    try:
        items = db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).all()

        result = []
        total = 0

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if dish:
                subtotal = dish.price * item.quantity
                total += subtotal

                result.append({
                    "dish_id": dish.id,
                    "dish": dish.name,
                    "quantity": item.quantity,
                    "price": dish.price,
                    "subtotal": subtotal
                })

        return {
            "items": result,
            "total": total
        }

    finally:
        db.close()


# ---------------- TOOL 5: PREVIEW ORDER ----------------

@mcp.tool()
def preview_order():
    """Preview cart and generate confirmation ID."""

    user_id = current_user_id.get()

    if not user_id:
        return {"error": "Authentication required"}

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {"error": "User not found"}

        items = db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).all()

        if not items:
            return {"error": "Cart is empty"}

        total = 0

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                return {"error": "Dish not found"}

            restaurant = db.query(Restaurant).filter(
                Restaurant.id == dish.restaurant_id
            ).first()

            if not restaurant or not restaurant.is_open:
                return {"error": "Restaurant is closed"}

            total += dish.price * item.quantity

        confirmation_id = str(uuid.uuid4())

        db.add(Order(
            user_id=user_id,
            total_amount=total,
            status="PREVIEW",
            confirmation_id=confirmation_id
        ))

        db.commit()

        return {
            "confirmation_id": confirmation_id,
            "total_amount": total,
            "budget": user.budget,
            "additional_confirmation_required": total > 2000,
            "message": (
                "Additional confirmation required"
                if total > 2000
                else "Please confirm before ordering"
            )
        }

    finally:
        db.close()


# ---------------- TOOL 6: PLACE ORDER ----------------

@mcp.tool()
def place_order(
    confirmation_id: str,
    additional_confirmation: bool = False
):
    """Place order using valid preview confirmation."""

    user_id = current_user_id.get()

    if not user_id:
        return {"error": "Authentication required"}

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.confirmation_id == confirmation_id,
            Order.user_id == user_id,
            Order.status == "PREVIEW"
        ).first()

        if not order:
            return {"error": "Invalid confirmation ID"}

        if order.total_amount > 2000 and not additional_confirmation:
            return {
                "error": "Additional confirmation required",
                "total_amount": order.total_amount
            }

        order.status = "PLACED"

        db.query(CartItem).filter(
            CartItem.user_id == user_id
        ).delete()

        db.commit()

        return {
            "order_id": order.id,
            "status": order.status,
            "total": order.total_amount
        }

    finally:
        db.close()


# ---------------- TOOL 7: TRACK ORDER ----------------

@mcp.tool()
def track_order(order_id: int):
    """Track authenticated user's order."""

    user_id = current_user_id.get()

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        return {
            "order_id": order.id,
            "status": order.status,
            "total": order.total_amount
        }

    finally:
        db.close()


# ---------------- TOOL 8: CANCEL ORDER ----------------

@mcp.tool()
def cancel_order(order_id: int):
    """Cancel authenticated user's order."""

    user_id = current_user_id.get()

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        if order.status in ["DELIVERED", "CANCELLED"]:
            return {"error": "Order cannot be cancelled"}

        order.status = "CANCELLED"
        db.commit()

        return {
            "message": "Order cancelled",
            "order_id": order.id,
            "status": order.status
        }

    finally:
        db.close()


# ---------------- RUN SERVER ----------------

app = mcp.streamable_http_app()
app.add_middleware(AuthMiddleware)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001
    )