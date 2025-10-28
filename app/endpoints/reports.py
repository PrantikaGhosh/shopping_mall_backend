from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from datetime import datetime, timedelta, date

from app.schemas.reports import DateRangeRequest, DataPoint, GraphResponse
from app.models.inventory_transaction import Transaction, Inventory
from app.endpoints.user import authenticate_admin, get_db
from app.schemas.reports import (
    AssociationRequest, AssociationResponse, AssociationItem
)
from app.schemas.reports import (
    TransactionDateRangeRequest,
    TransactionDateRangeResponse,
)

from app.schemas.reports import (
    TransactionDateRangeRequest,
    TransactionDateRangeResponse,
    ViewTransactionsRequest,
    ViewTransactionsResponse,
    TransactionGroup,
    TransactionItem,
)

router = APIRouter(tags=["Reports"])

def _validate_dates(start_date, end_date):
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date must be on or before end_date"
        )

@router.post("/sales-revenue", response_model=GraphResponse)
def sales_revenue(
    req: DateRangeRequest,
    db = Depends(get_db)
):
    # 1. Auth & dates
    authenticate_admin(req.email, req.auth_token, db)
    _validate_dates(req.start_date, req.end_date)

    # 2. Aggregate revenue per day
    rows = (
        db.query(
            func.date(Transaction.timestamp).label("date"),
            func.sum(Transaction.amount * Transaction.quantity).label("total")
        )
        .filter(
            Transaction.money_status == "in",
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
        )
        .group_by(func.date(Transaction.timestamp))
        .all()
    )
    rev_map = {r.date: r.total for r in rows}

    # 3. Build full series
    data = []
    cur = req.start_date
    while cur <= req.end_date:
        data.append(DataPoint(date=cur, value=int(rev_map.get(cur, 0))))
        cur += timedelta(days=1)
    return GraphResponse(data=data)


@router.post("/purchase-cost", response_model=GraphResponse)
def purchase_cost(
    req: DateRangeRequest,
    db = Depends(get_db)
):
    authenticate_admin(req.email, req.auth_token, db)
    _validate_dates(req.start_date, req.end_date)

    rows = (
        db.query(
            func.date(Transaction.timestamp).label("date"),
            func.sum(Transaction.amount * Transaction.quantity).label("total")
        )
        .filter(
            Transaction.money_status == "out",
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
        )
        .group_by(func.date(Transaction.timestamp))
        .all()
    )
    cost_map = {r.date: r.total for r in rows}

    data = []
    cur = req.start_date
    while cur <= req.end_date:
        data.append(DataPoint(date=cur, value=int(cost_map.get(cur, 0))))
        cur += timedelta(days=1)
    return GraphResponse(data=data)


@router.post("/gross-profit", response_model=GraphResponse)
def gross_profit(
    req: DateRangeRequest,
    db = Depends(get_db)
):
    authenticate_admin(req.email, req.auth_token, db)
    _validate_dates(req.start_date, req.end_date)

    # sales
    sales = dict(
        db.query(
            func.date(Transaction.timestamp),
            func.sum(Transaction.amount * Transaction.quantity)
        )
        .filter(
            Transaction.money_status == "in",
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
        )
        .group_by(func.date(Transaction.timestamp))
        .all()
    )
    # cost
    costs = dict(
        db.query(
            func.date(Transaction.timestamp),
            func.sum(Transaction.amount * Transaction.quantity)
        )
        .filter(
            Transaction.money_status == "out",
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
        )
        .group_by(func.date(Transaction.timestamp))
        .all()
    )

    data = []
    cur = req.start_date
    while cur <= req.end_date:
        profit = sales.get(cur, 0) - costs.get(cur, 0)
        data.append(DataPoint(date=cur, value=int(profit)))
        cur += timedelta(days=1)
    return GraphResponse(data=data)


@router.post("/association", response_model=AssociationResponse)
def association_rules(req: AssociationRequest, db=Depends(get_db)):
    # 1. Admin auth & date check
    authenticate_admin(req.email, req.auth_token, db)
    _validate_dates(req.start_date, req.end_date)

    # 2. Check the target product exists
    product = db.query(Inventory).get(req.product_id)
    if not product:
        raise HTTPException(404, "Product not found")

    # 3. Build baskets by exact timestamp
    baskets = []
    rows = (
        db.query(Transaction.timestamp)
          .filter(
            Transaction.money_status == "in",
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
          )
          .group_by(Transaction.timestamp)
          .all()
    )
    for (ts,) in rows:
        items = db.query(Transaction.product_id) \
                  .filter(
                    Transaction.money_status == "in",
                    Transaction.timestamp == ts
                  ).all()
        basket = {pid for (pid,) in items}
        if basket:
            baskets.append(basket)

    # 4. Support count for A
    support_A = sum(1 for b in baskets if req.product_id in b)
    if support_A == 0:
        return AssociationResponse(recommendations=[])

    # 5. Count co-occurrences
    counts = {}
    for b in baskets:
        if req.product_id in b:
            for pid in b:
                if pid != req.product_id:
                    counts[pid] = counts.get(pid, 0) + 1

    # 6. Compute confidence ≥ 75% and fetch names
    threshold = req.confidence / 100.0
    recs = []
    for pid, cnt in counts.items():
        conf = cnt / support_A
        if conf >= threshold:
            inv = db.query(Inventory).get(pid)
            # only include if product still exists
            if inv:
                recs.append(AssociationItem(
                    product_id=pid,
                    product_name=inv.product_name,
                    confidence=round(conf, 2)
                ))

    return AssociationResponse(recommendations=recs)

@router.post(
    "/transaction-dates",
    response_model=TransactionDateRangeResponse
)
def transaction_date_range(
    req: TransactionDateRangeRequest,   # <-- only email & auth_token
    db = Depends(get_db)
):
    authenticate_admin(req.email, req.auth_token, db)

    min_date, max_date = db.query(
        func.min(func.date(Transaction.timestamp)),
        func.max(func.date(Transaction.timestamp))
    ).one()

    if min_date is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No transactions found")

    return TransactionDateRangeResponse(
        start_date=min_date,
        end_date=max_date
    )
    
@router.post(
    "/view-transactions",
    response_model=ViewTransactionsResponse
)
def view_transactions_grouped(
    req: ViewTransactionsRequest,
    db = Depends(get_db)
):
    # 1. Auth & date check
    authenticate_admin(req.email, req.auth_token, db)
    _validate_dates(req.start_date, req.end_date)

    # 2. Fetch raw rows, including timestamp
    rows = (
        db.query(
            Transaction.timestamp,
            Transaction.product_id,
            Inventory.product_name,
            Transaction.money_status,
            Transaction.quantity,
            Transaction.amount
        )
        .join(Inventory, Transaction.product_id == Inventory.product_id)
        .filter(
            Transaction.timestamp >= datetime.combine(req.start_date, datetime.min.time()),
            Transaction.timestamp <= datetime.combine(req.end_date,   datetime.max.time())
        )
        .order_by(Transaction.timestamp)
        .all()
    )

    # 3. Group by exact timestamp
    grouped = {}
    for ts, pid, name, status, qty, amt in rows:
        if ts not in grouped:
            grouped[ts] = []
        grouped[ts].append(
            TransactionItem(
                product_id=pid,
                product_name=name,
                money_status=status,
                quantity=qty,
                amount=amt
            )
        )

    # 4. Build the response list, sorted by timestamp
    result = [
        TransactionGroup(timestamp=ts, items=grouped[ts])
        for ts in sorted(grouped)
    ]

    return ViewTransactionsResponse(transactions=result)
