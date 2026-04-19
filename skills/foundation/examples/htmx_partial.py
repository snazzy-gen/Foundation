from fastapi import FastAPI, Request, Header
from fastapi.templating import Jinja2Templates
from typing import Optional

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

@app.get("/items")
async def read_items(
    request: Request, 
    hx_request: Optional[str] = Header(None)
):
    items = ["Task 1", "Task 2", "Task 3"]
    
    # 🔹 FOUNDATION PATTERN: Use HTMX for partial updates
    # If the request comes from HTMX, return ONLY the fragment.
    # Otherwise, return the full page with layout.
    
    if hx_request:
        # Return only the items list fragment
        return templates.TemplateResponse(
            "partials/item_list.html", 
            {"request": request, "items": items}
        )
    
    # Return the full page
    return templates.TemplateResponse(
        "items.html", 
        {"request": request, "items": items}
    )

@app.post("/items/add")
async def add_item(
    request: Request, 
    item_name: str,
    hx_request: Optional[str] = Header(None)
):
    # Logic to add item to DB...
    new_item = item_name
    
    # 🔹 Return only the single new item fragment for HTMX 'hx-swap="beforeend"'
    return templates.TemplateResponse(
        "partials/item.html", 
        {"request": request, "item": new_item}
    )
