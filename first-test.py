from decimal import Decimal
from datetime import datetime
from sqlalchemy import String, DateTime, func, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, selectinload

class base(DeclarativeBase):
    pass

class Order(base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    tracking_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(255))
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
        
class Wallet(base):
    __tablename__ = "wallet"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(unique=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2),default=0.00)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True), server_default=func.now())

with Session(engine) as session:
    new_wallet = Wallet(user_id=101, currency="USD")
    session.add(new_wallet)
    session.flush()
    print(f"Created wallet ID inside tx: {new_wallet.id}")
    session.commit()

def place_order(session: Session, user_id: int, amount: Decimal):
    order = Order(user_id=user_id, total=amount)
    session.add(order)
    session.flush()
    print(f"new order ID inside tx: {order.id}, note: {order.notes}")

    log = OrderLog(order_id=order.id, message="Order created")
    session.add(log)
    
    wallet = session.query(Wallet).filter_by(user_id=user_id).one()
    wallet.balance -= amount
    if wallet.balance < 0:
        raise ValueError("Insufficient funds!")
        
    session.commit()

# Select one record

stmt = select(Wallet).where(Wallet.user_id == user_id)
wallet = session.scalars(stmt).one()

# Select all records

stmt_all = select(Order).where(Order.user_id == user_id)
order = session.scalars(stmt_all).all()

# Solution N+1 problem with selectinload

stmt = select(Wallet).options(selectinload(Wallet.user_id))
users_wallet = session.scalars(stmt).all()

for user_wallet in users_wallets:
    print(user_wallet.user_id)
    
stmt = (
    select(Customer)
    .order_by(Customer.id.desc())
    .limit(5)
    .options(
        selectinload(Customer.orders).selectinload(Order.items)
    )
)

customers = session.scalars(stmt).all()

for customer in customers:
    for order in customer.orders:
        for item in order.items:
            print(f"Customer {customer.id} | Order {order.id} | Item {item.id}")

def withdraw(session: Session, user_id: int, amount: Decimal):
    stmt = (
        select(Wallet).
        where(Wallet.user_id == user_id).
        with_for_update()
    )
    wallet = session.scalars(stmt).one()

    if wallet.balance < amount:
        raise ValueError("Insufficient funds")

    wallet.balance -= amount
    session.commit()


def transfer_funds(
    session: Session, from_user_id: int, to_user_id: int, amount: Decimal
) -> None:
    if amount <= 0:
        raise ValueError("Transfer amount must be positive")
    if from_user_id == to_user_id:
        raise ValueError("Cannot transfer to the same wallet")

    stmt = (
        select(Wallet)
        .where(Wallet.user_id.in_([from_user_id, to_user_id]))
        .order_by(Wallet.user_id.asc())  # کلید اصلی جلوگیری از Deadlock!
        .with_for_update()
    )
    wallets = {w.user_id: w for w in session.scalars(stmt).all()}

    if len(wallets) != 2:
        raise ValueError("One or both wallets not found")

    from_wallet = wallets[from_user_id]
    to_wallet = wallets[to_user_id]

    if from_wallet.balance < amount:
        raise ValueError("Insufficient funds")

    from_wallet.balance -= amount
    to_wallet.balance += amount
    session.commit()