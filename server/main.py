import os
import re
import threading
import uuid
from datetime import date, datetime, timedelta
from fastapi import FastAPI, HTTPException, Path, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from typing import Annotated, List, Optional
from pydantic import BaseModel, Field, field_validator
from mock_data import inventory_items, orders, demand_forecasts, backlog_items, spending_summary, monthly_spending, category_spending, recent_transactions, purchase_orders


def docs_enabled() -> bool:
    """Interactive API docs (/docs, /redoc, /openapi.json) are on unless ENABLE_DOCS is falsy.

    Enabled by default for local development. Set ENABLE_DOCS=0 for any shared deployment.
    """
    return os.environ.get("ENABLE_DOCS", "1").strip().lower() not in ("0", "false", "no", "off", "")


_DOCS = docs_enabled()
app = FastAPI(
    title="Factory Inventory Management System",
    docs_url="/docs" if _DOCS else None,
    redoc_url="/redoc" if _DOCS else None,
    openapi_url="/openapi.json" if _DOCS else None,
)

# Compress larger JSON responses (orders, inventory, etc.)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Input size limits for query filters and path IDs
MAX_FILTER_LENGTH = 100
MAX_MONTH_LENGTH = 20
MAX_ID_LENGTH = 64

WarehouseFilter = Annotated[Optional[str], Query(max_length=MAX_FILTER_LENGTH)]
CategoryFilter = Annotated[Optional[str], Query(max_length=MAX_FILTER_LENGTH)]
StatusFilter = Annotated[Optional[str], Query(max_length=MAX_FILTER_LENGTH)]
MonthFilter = Annotated[Optional[str], Query(max_length=MAX_MONTH_LENGTH)]

# Pagination: optional, and omitting both params returns the full list (backwards compatible)
MAX_PAGE_LIMIT = 1000
LimitParam = Annotated[Optional[int], Query(ge=1, le=MAX_PAGE_LIMIT)]
OffsetParam = Annotated[int, Query(ge=0)]


def paginate(items: list, limit: Optional[int], offset: int, response: Optional[Response] = None) -> list:
    """Slice items by offset/limit. Sets X-Total-Count to the unpaginated length."""
    if response is not None:
        response.headers["X-Total-Count"] = str(len(items))
    if limit is None:
        return items[offset:] if offset else items
    return items[offset:offset + limit]


QUARTER_RE = re.compile(r"^Q([1-4])-(\d{4})$")


def _months_for(month: str) -> Optional[set]:
    """Return the set of YYYY-MM values a month/quarter filter selects."""
    quarter = QUARTER_RE.match(month)
    if quarter:
        q, year = int(quarter.group(1)), quarter.group(2)
        return {f"{year}-{m:02d}" for m in range(3 * q - 2, 3 * q + 1)}
    return {month}


def filter_by_month(items: list, month: Optional[str]) -> list:
    """Filter items by exact year-month (YYYY-MM) or quarter (Qn-YYYY) on order_date.

    Matching is exact on order_date[:7], so "2025-1" matches nothing rather than
    October to December. Unrecognised values match no items.
    """
    if not month or month == 'all':
        return items
    months = _months_for(month)
    return [item for item in items if (item.get('order_date') or '')[:7] in months]

def apply_filters(items: list, warehouse: Optional[str] = None, category: Optional[str] = None,
                 status: Optional[str] = None) -> list:
    """Apply common filters to a list of items"""
    filtered = items

    if warehouse and warehouse != 'all':
        filtered = [item for item in filtered if item.get('warehouse') == warehouse]

    if category and category != 'all':
        filtered = [item for item in filtered if item.get('category', '').lower() == category.lower()]

    if status and status != 'all':
        filtered = [item for item in filtered if item.get('status', '').lower() == status.lower()]

    return filtered

# CORS middleware: only the local frontend by default; override with a
# comma-separated CORS_ORIGINS env var.
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],
)

# Data models
class InventoryItem(BaseModel):
    id: str
    sku: str
    name: str
    category: str
    warehouse: str
    quantity_on_hand: int
    reorder_point: int
    unit_cost: float
    location: str
    last_updated: str

class Order(BaseModel):
    id: str
    order_number: str
    customer: str
    items: List[dict]
    status: str
    order_date: str
    expected_delivery: str
    total_value: float
    actual_delivery: Optional[str] = None
    warehouse: Optional[str] = None
    category: Optional[str] = None

class DemandForecast(BaseModel):
    id: str
    item_sku: str
    item_name: str
    current_demand: int
    forecasted_demand: int
    trend: str
    period: str
    unit_cost: float
    lead_time_days: int

class BacklogItem(BaseModel):
    id: str
    order_id: str
    item_sku: str
    item_name: str
    quantity_needed: int
    quantity_available: int
    days_delayed: int
    priority: str
    has_purchase_order: Optional[bool] = False
    purchase_order_id: Optional[str] = None

def _validate_iso_date(value: str) -> str:
    """Ensure a string is a valid YYYY-MM-DD date."""
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError("must be a valid date in YYYY-MM-DD format")
    if len(value) != 10:
        raise ValueError("must be a valid date in YYYY-MM-DD format")
    return value

class PurchaseOrder(BaseModel):
    id: str
    backlog_item_id: str
    supplier_name: str
    quantity: int
    unit_cost: float
    expected_delivery_date: str
    status: str
    created_date: str
    notes: Optional[str] = None

class CreatePurchaseOrderRequest(BaseModel):
    backlog_item_id: str = Field(min_length=1, max_length=MAX_ID_LENGTH)
    supplier_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(gt=0, le=1_000_000)
    unit_cost: float = Field(gt=0, le=1_000_000)
    expected_delivery_date: str
    notes: Optional[str] = Field(default=None, max_length=2000)

    @field_validator("supplier_name")
    @classmethod
    def supplier_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("expected_delivery_date")
    @classmethod
    def delivery_date_valid(cls, value: str) -> str:
        return _validate_iso_date(value)

TASK_PRIORITIES = ("high", "medium", "low")

class Task(BaseModel):
    id: str
    title: str
    priority: str
    dueDate: str
    status: str

class CreateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: str = "medium"
    dueDate: str

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("priority")
    @classmethod
    def priority_valid(cls, value: str) -> str:
        if value not in TASK_PRIORITIES:
            raise ValueError(f"must be one of {', '.join(TASK_PRIORITIES)}")
        return value

    @field_validator("dueDate")
    @classmethod
    def due_date_valid(cls, value: str) -> str:
        return _validate_iso_date(value)

# In-memory stores (reset on server restart).
# Stores are capped to bound memory use. When a store is full, new writes are
# rejected with 429 (existing data is never silently dropped).
MAX_TASKS = 500
MAX_SUBMITTED_ORDERS = 500

tasks: List[dict] = []
store_lock = threading.Lock()

class RestockRecommendation(BaseModel):
    sku: str
    name: str
    trend: str
    current_demand: int
    forecasted_demand: int
    quantity: int
    unit_cost: float
    line_total: float
    lead_time_days: int

class RestockPlan(BaseModel):
    budget: float
    items: List[RestockRecommendation]
    total_cost: float
    remaining_budget: float
    lead_time_days: int

MAX_RESTOCK_BUDGET = 10_000_000

class RestockOrderRequest(BaseModel):
    budget: float = Field(gt=0, le=MAX_RESTOCK_BUDGET)

class SubmittedOrder(BaseModel):
    id: str
    order_number: str
    items: List[RestockRecommendation]
    total_cost: float
    budget: float
    status: str
    submitted_date: str
    lead_time_days: int
    expected_delivery: str

# In-memory store for submitted restocking orders (reset on server restart)
submitted_orders: List[dict] = []
submitted_orders_lock = threading.Lock()

TREND_PRIORITY = {"increasing": 0, "stable": 1, "decreasing": 2}

def build_restock_plan(forecasts: list, budget: float) -> dict:
    """Greedily allocate budget to forecast items with a positive demand gap.

    Items are ranked by trend (increasing, stable, decreasing), then by demand gap
    (largest first), then by SKU so ties are deterministic. Items with no positive gap
    are never restocked. Each item receives up to its full gap; the remaining budget
    carries on to later, possibly cheaper, items.
    """
    budget_cents = int(round(budget * 100))
    candidates = [f for f in forecasts if f["forecasted_demand"] - f["current_demand"] > 0]
    candidates.sort(key=lambda f: (
        TREND_PRIORITY.get(f["trend"], len(TREND_PRIORITY)),
        -(f["forecasted_demand"] - f["current_demand"]),
        f["item_sku"],
    ))

    # Work in cents to avoid float drift
    remaining_cents = budget_cents
    items = []
    for f in candidates:
        cost_cents = int(round(f["unit_cost"] * 100))
        if cost_cents <= 0:
            continue
        gap = f["forecasted_demand"] - f["current_demand"]
        quantity = min(gap, remaining_cents // cost_cents)
        if quantity <= 0:
            continue
        line_cents = quantity * cost_cents
        remaining_cents -= line_cents
        items.append({
            "sku": f["item_sku"],
            "name": f["item_name"],
            "trend": f["trend"],
            "current_demand": f["current_demand"],
            "forecasted_demand": f["forecasted_demand"],
            "quantity": quantity,
            "unit_cost": f["unit_cost"],
            "line_total": line_cents / 100,
            "lead_time_days": f["lead_time_days"],
        })

    total_cents = sum(int(round(i["line_total"] * 100)) for i in items)
    return {
        "budget": budget_cents / 100,
        "items": items,
        "total_cost": total_cents / 100,
        "remaining_budget": remaining_cents / 100,
        "lead_time_days": max((i["lead_time_days"] for i in items), default=0),
    }

# API endpoints
@app.get("/")
def root():
    return {"message": "Factory Inventory Management System API", "version": "1.0.0"}

@app.get("/api/inventory", response_model=List[InventoryItem])
def get_inventory(
    warehouse: WarehouseFilter = None,
    category: CategoryFilter = None
):
    """Get all inventory items with optional filtering"""
    return apply_filters(inventory_items, warehouse, category)

@app.get("/api/inventory/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: Annotated[str, Path(max_length=MAX_ID_LENGTH)]):
    """Get a specific inventory item"""
    item = next((item for item in inventory_items if item["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.get("/api/orders", response_model=List[Order])
def get_orders(
    response: Response,
    warehouse: WarehouseFilter = None,
    category: CategoryFilter = None,
    status: StatusFilter = None,
    month: MonthFilter = None,
    limit: LimitParam = None,
    offset: OffsetParam = 0,
):
    """Get all orders with optional filtering and optional limit/offset pagination"""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    return paginate(filtered_orders, limit, offset, response)

@app.get("/api/orders/{order_id}", response_model=Order)
def get_order(order_id: Annotated[str, Path(max_length=MAX_ID_LENGTH)]):
    """Get a specific order"""
    order = next((order for order in orders if order["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/api/demand", response_model=List[DemandForecast])
def get_demand_forecasts():
    """Get demand forecasts"""
    return demand_forecasts

@app.get("/api/restocking/recommendations", response_model=RestockPlan)
def get_restock_recommendations(budget: float = Query(..., ge=0, le=MAX_RESTOCK_BUDGET)):
    """Recommend forecast items to restock within the given budget"""
    return build_restock_plan(demand_forecasts, budget)

@app.post("/api/restocking/orders", response_model=SubmittedOrder, status_code=201)
def place_restock_order(request: RestockOrderRequest):
    """Submit a restocking order built from the recommendations for the given budget"""
    plan = build_restock_plan(demand_forecasts, request.budget)
    if not plan["items"]:
        raise HTTPException(status_code=400, detail="Budget is too small to restock any item")

    now = datetime.now().replace(microsecond=0)
    with submitted_orders_lock:
        if len(submitted_orders) >= MAX_SUBMITTED_ORDERS:
            raise HTTPException(
                status_code=429,
                detail=f"Restocking order limit reached ({MAX_SUBMITTED_ORDERS}). Restart the server to reset demo data.",
            )
        sequence = len(submitted_orders) + 1
        order = {
            "id": str(sequence),
            "order_number": f"RST-{now.year}-{sequence:04d}",
            "items": plan["items"],
            "total_cost": plan["total_cost"],
            "budget": plan["budget"],
            "status": "Submitted",
            "submitted_date": now.isoformat(),
            "lead_time_days": plan["lead_time_days"],
            "expected_delivery": (now + timedelta(days=plan["lead_time_days"])).isoformat(),
        }
        submitted_orders.append(order)
    return order

@app.get("/api/restocking/orders", response_model=List[SubmittedOrder])
def get_submitted_orders(response: Response, limit: LimitParam = None, offset: OffsetParam = 0):
    """Get submitted restocking orders, newest first, with optional limit/offset pagination"""
    return paginate(list(reversed(submitted_orders)), limit, offset, response)

@app.get("/api/backlog", response_model=List[BacklogItem])
def get_backlog():
    """Get backlog items with purchase order status"""
    # Add has_purchase_order flag to each backlog item
    po_by_backlog = {po["backlog_item_id"]: po["id"] for po in purchase_orders}
    result = []
    for item in backlog_items:
        item_dict = dict(item)
        po_id = po_by_backlog.get(item["id"])
        item_dict["has_purchase_order"] = po_id is not None
        item_dict["purchase_order_id"] = po_id
        result.append(item_dict)
    return result

@app.post("/api/purchase-orders", response_model=PurchaseOrder, status_code=201)
def create_purchase_order(request: CreatePurchaseOrderRequest):
    """Create a purchase order for a backlog item (one PO per backlog item)."""
    if not any(b["id"] == request.backlog_item_id for b in backlog_items):
        raise HTTPException(status_code=404, detail="Backlog item not found")

    with store_lock:
        if any(po["backlog_item_id"] == request.backlog_item_id for po in purchase_orders):
            raise HTTPException(
                status_code=409,
                detail="Backlog item already has a purchase order",
            )
        po = {
            "id": f"PO-{len(purchase_orders) + 1:04d}",
            **request.model_dump(),
            "status": "Pending",
            "created_date": datetime.now().replace(microsecond=0).isoformat(),
        }
        purchase_orders.append(po)
    return po

@app.get("/api/purchase-orders/{backlog_item_id}", response_model=PurchaseOrder)
def get_purchase_order_by_backlog_item(backlog_item_id: Annotated[str, Path(max_length=MAX_ID_LENGTH)]):
    """Get the purchase order for a backlog item."""
    po = next((p for p in purchase_orders if p["backlog_item_id"] == backlog_item_id), None)
    if po is None:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    return po

@app.get("/api/tasks", response_model=List[Task])
def get_tasks(response: Response, limit: LimitParam = None, offset: OffsetParam = 0):
    """Get all tasks, newest first, with optional limit/offset pagination."""
    return paginate(list(reversed(tasks)), limit, offset, response)

@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(request: CreateTaskRequest):
    """Create a task."""
    task = {"id": f"task-{uuid.uuid4().hex[:12]}", **request.model_dump(), "status": "pending"}
    with store_lock:
        if len(tasks) >= MAX_TASKS:
            raise HTTPException(
                status_code=429,
                detail=f"Task limit reached ({MAX_TASKS}). Delete existing tasks before adding more.",
            )
        tasks.append(task)
    return task

def _find_task(task_id: str) -> dict:
    task = next((t for t in tasks if t["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.patch("/api/tasks/{task_id}", response_model=Task)
def toggle_task(task_id: Annotated[str, Path(max_length=MAX_ID_LENGTH)]):
    """Toggle a task between pending and completed."""
    with store_lock:
        task = _find_task(task_id)
        task["status"] = "pending" if task["status"] == "completed" else "completed"
        return task

@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: Annotated[str, Path(max_length=MAX_ID_LENGTH)]):
    """Delete a task."""
    with store_lock:
        tasks.remove(_find_task(task_id))

def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    """Parse an ISO date/datetime string, returning None when invalid."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _stock_level(inv_item: Optional[dict]) -> str:
    if not inv_item:
        return "Unknown"
    return "In Stock" if inv_item["quantity_on_hand"] > inv_item["reorder_point"] else "Low Stock"


def _order_stats(filtered_orders: list) -> dict:
    """Aggregate order totals used by the dashboard charts and KPIs."""
    status_counts = {"delivered": 0, "shipped": 0, "processing": 0, "backordered": 0}
    orders_by_month = [0] * 12
    revenue_by_month = [0.0] * 12
    total_value = 0.0
    delivered = 0
    on_time = 0
    days_total = 0
    days_count = 0

    for order in filtered_orders:
        total_value += order.get("total_value") or 0
        status = (order.get("status") or "").lower()
        if status in status_counts:
            status_counts[status] += 1

        order_dt = _parse_dt(order.get("order_date"))
        if order_dt:
            orders_by_month[order_dt.month - 1] += 1
            revenue_by_month[order_dt.month - 1] += order.get("total_value") or 0

        if status == "delivered":
            delivered += 1
            actual = _parse_dt(order.get("actual_delivery"))
            expected = _parse_dt(order.get("expected_delivery"))
            if actual and expected and actual <= expected:
                on_time += 1
            if order_dt and actual:
                days_total += round((actual - order_dt).total_seconds() / 86400)
                days_count += 1

    order_count = len(filtered_orders)
    return {
        "order_count": order_count,
        "avg_order_value": round(total_value / order_count, 2) if order_count else 0,
        "status_counts": status_counts,
        "orders_by_month": orders_by_month,
        "revenue_by_month": [round(v, 2) for v in revenue_by_month],
        "on_time_rate": round(on_time / delivered * 100, 2) if delivered else 0,
        "avg_fulfillment_days": round(days_total / days_count, 2) if days_count else 0,
    }


def _top_products(filtered_orders: list, filtered_inventory: list, inventory_filtered: bool, limit: int = 12) -> list:
    """Aggregate ordered products (O(1) inventory lookups) for the dashboard table."""
    inv_by_sku = {}
    for item in filtered_inventory:
        inv_by_sku.setdefault(item["sku"], item)

    products = {}
    for order in filtered_orders:
        order_date = order.get("order_date")
        for line in order.get("items") or []:
            sku = line["sku"]
            inv_item = inv_by_sku.get(sku)
            if inv_item is None and inventory_filtered:
                continue
            product = products.get(sku)
            if product is None:
                product = products[sku] = {
                    "name": line["name"],
                    "sku": sku,
                    "category": inv_item["category"] if inv_item else "Unknown",
                    "warehouse": inv_item["warehouse"] if inv_item else "Unknown",
                    "units_ordered": 0,
                    "revenue": 0,
                    "stock_level": _stock_level(inv_item),
                    "quantity_on_hand": inv_item["quantity_on_hand"] if inv_item else None,
                    "reorder_point": inv_item["reorder_point"] if inv_item else None,
                    "first_order_date": order_date,
                }
            elif order_date and (not product["first_order_date"] or order_date < product["first_order_date"]):
                product["first_order_date"] = order_date
            product["units_ordered"] += line["quantity"]
            product["revenue"] += line["quantity"] * line["unit_price"]

    ranked = sorted(
        products.values(),
        key=lambda p: (p["first_order_date"] or "9999-12-31", -p["revenue"]),
    )
    for p in ranked:
        p["revenue"] = round(p["revenue"], 2)
    return ranked[:limit]


@app.get("/api/dashboard/summary")
def get_dashboard_summary(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get summary statistics for dashboard with optional filtering.

    Besides the original totals, returns the order aggregates the dashboard
    used to compute in the browser from the full order list.
    """
    # Filter inventory
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    # Filter orders
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)

    total_inventory_value = sum(item["quantity_on_hand"] * item["unit_cost"] for item in filtered_inventory)
    low_stock_items = len([item for item in filtered_inventory if item["quantity_on_hand"] <= item["reorder_point"]])
    pending_orders = len([order for order in filtered_orders if order["status"] in ["Processing", "Backordered"]])
    total_backlog_items = len(backlog_items)

    # Inventory value per category; with a month filter only SKUs that were ordered count
    if not month or month == 'all':
        category_items = filtered_inventory
    else:
        ordered_skus = {line["sku"] for o in filtered_orders for line in (o.get("items") or [])}
        category_items = [i for i in filtered_inventory if i["sku"] in ordered_skus]
    category_totals = {}
    for item in category_items:
        key = item["category"].lower()
        entry = category_totals.setdefault(key, {"name": item["category"], "value": 0.0, "count": 0})
        entry["value"] += item["quantity_on_hand"] * item["unit_cost"]
        entry["count"] += 1
    inventory_by_category = [
        {**entry, "value": round(entry["value"], 2)} for entry in category_totals.values()
    ]

    inventory_filtered = bool(
        (warehouse and warehouse != 'all') or (category and category != 'all')
    )

    return {
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_items": low_stock_items,
        "pending_orders": pending_orders,
        "total_backlog_items": total_backlog_items,
        "total_orders_value": sum(order["total_value"] for order in filtered_orders),
        **_order_stats(filtered_orders),
        "inventory_by_category": inventory_by_category,
        "top_products": _top_products(filtered_orders, filtered_inventory, inventory_filtered),
    }

@app.get("/api/spending/summary")
def get_spending_summary():
    """Get spending summary statistics"""
    return spending_summary

@app.get("/api/spending/monthly")
def get_monthly_spending():
    """Get monthly spending breakdown"""
    return monthly_spending

@app.get("/api/spending/categories")
def get_category_spending():
    """Get spending by category"""
    return category_spending

@app.get("/api/spending/transactions")
def get_recent_transactions():
    """Get recent transactions"""
    return recent_transactions

@app.get("/api/reports/quarterly")
def get_quarterly_reports(
    warehouse: WarehouseFilter = None,
    category: CategoryFilter = None,
    status: StatusFilter = None,
    month: MonthFilter = None
):
    """Get quarterly performance reports, honoring the global filters"""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    quarters = {}

    for order in filtered_orders:
        order_date = order.get('order_date', '')
        # Determine quarter
        if '2025-01' in order_date or '2025-02' in order_date or '2025-03' in order_date:
            quarter = 'Q1-2025'
        elif '2025-04' in order_date or '2025-05' in order_date or '2025-06' in order_date:
            quarter = 'Q2-2025'
        elif '2025-07' in order_date or '2025-08' in order_date or '2025-09' in order_date:
            quarter = 'Q3-2025'
        elif '2025-10' in order_date or '2025-11' in order_date or '2025-12' in order_date:
            quarter = 'Q4-2025'
        else:
            continue

        if quarter not in quarters:
            quarters[quarter] = {
                'quarter': quarter,
                'total_orders': 0,
                'total_revenue': 0,
                'delivered_orders': 0,
                'avg_order_value': 0
            }

        quarters[quarter]['total_orders'] += 1
        quarters[quarter]['total_revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            quarters[quarter]['delivered_orders'] += 1

    # Calculate averages and fulfillment rate
    result = []
    for q, data in quarters.items():
        if data['total_orders'] > 0:
            data['avg_order_value'] = round(data['total_revenue'] / data['total_orders'], 2)
            data['fulfillment_rate'] = round((data['delivered_orders'] / data['total_orders']) * 100, 1)
        result.append(data)

    # Sort by quarter
    result.sort(key=lambda x: x['quarter'])
    return result

@app.get("/api/reports/monthly-trends")
def get_monthly_trends(
    warehouse: WarehouseFilter = None,
    category: CategoryFilter = None,
    status: StatusFilter = None,
    month: MonthFilter = None
):
    """Get month-over-month trends, honoring the global filters"""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    months = {}

    for order in filtered_orders:
        order_date = order.get('order_date', '')
        if not order_date:
            continue

        # Extract month (format: YYYY-MM-DD)
        month = order_date[:7]  # Gets YYYY-MM

        if month not in months:
            months[month] = {
                'month': month,
                'order_count': 0,
                'revenue': 0,
                'delivered_count': 0
            }

        months[month]['order_count'] += 1
        months[month]['revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            months[month]['delivered_count'] += 1

    # Convert to list and sort
    result = list(months.values())
    result.sort(key=lambda x: x['month'])
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=8001)
