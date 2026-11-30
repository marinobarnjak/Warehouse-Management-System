from datetime import date
import math
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from api.dependencies import get_db, get_transactional_db
from schemas.pagination import PaginatedResponse
from services.inventory_services import InventoryService
from services.product_service import ProductService
from schemas.inventory import StockMovementCreate, StockMovementResponse
from schemas.product import ProductResponse

router = APIRouter(prefix="/inventory", tags=["Inventory"])

@router.post("/receive", status_code=201)
def receive_stock(stock_movement: StockMovementCreate, session: Session = Depends(get_transactional_db, scope="function")):
    product_service = ProductService(session)
    inventory_service = InventoryService(session, product_service)

    inventory_service.receive_stock(stock_movement.sku, stock_movement.quantity)

    return {
    "message": "Stock received successfully",
    "sku": stock_movement.sku,
    "quantity": stock_movement.quantity,
    "current_stock": inventory_service.get_stock(stock_movement.sku)
}

@router.post("/issue", status_code=201)
def issue_stock(stock_movement: StockMovementCreate, session: Session = Depends(get_transactional_db, scope="function")):
    product_service = ProductService(session)
    inventory_service = InventoryService(session, product_service)
     
    inventory_service.issue_stock(stock_movement.sku, stock_movement.quantity)

    return {
        "message": "Stock issued successfully",
        "sku": stock_movement.sku,
        "quantity": stock_movement.quantity,
        "current_stock": inventory_service.get_stock(stock_movement.sku)
    }

@router.get("/stock/{sku}")
def get_stock(sku: str, session: Session = Depends(get_db)):
    product_service = ProductService(session)
    inventory_service = InventoryService(session, product_service)

    return {
        "message": f"Stock with the given SKU: {sku}",
        "sku": sku,
        "quantity": inventory_service.get_stock(sku)
    }

@router.get("/low-stock", response_model=PaginatedResponse[ProductResponse])
def get_low_stock_products(
    page: int = Query(1, gt=0),
    page_size: int = Query(10, ge=1, le=100),
    session: Session = Depends(get_db)
    ):

    product_service = ProductService(session)

    movements, total = product_service.get_all_products(page=page, page_size=page_size, low_stock=True)

    return PaginatedResponse[ProductResponse](
            items=movements, 
            total=total, 
            page=page, 
            page_size=page_size, 
            total_pages=math.ceil(total / page_size)
           )

@router.get("/movements", response_model=PaginatedResponse[StockMovementResponse])
def get_all_movements(
    page: int = Query(1, gt=0), 
    page_size: int = Query(10, ge=1, le=100), 
    sku: str = Query(default=None, max_length=100),
    movement_type: Literal["IN", "OUT"] | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    session: Session = Depends(get_db)
    ):

    movements, total = InventoryService(session).get_all_movements(page, page_size, sku, movement_type, date_from, date_to)
   
    return PaginatedResponse[StockMovementResponse](
        items=movements, 
        total=total, 
        page=page, 
        page_size=page_size, 
        total_pages=math.ceil(total / page_size)
       )