from decimal import Decimal
from datetime import datetime
from sqlalchemy import String, DateTime, func, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class base(DeclarativeBase):
    pass

class Order(base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    tracking_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(255))
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True, server_default=func.now())
    )
class Wallet(base):
    __tablename__ = "wallet"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(unique=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2),default=0.00)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True), server_default=func.now())

with Session(engine) as Session:
    new_wallet = Wallet(user_id=101, currency="USD")
    session.add(new_wallet)
    session.flush()
    print(f"Created wallet ID inside tx: {new_wallet.id}")
    session.commit()

    mew_order = Order(tracking_code="xkrrr2sql", notes="laptop elitebook")
    session.add(new_order)
    session.flush()
    print(f"new order ID inside tx: {new_order.id}, note: {new_order.notes}")
    session.commit()