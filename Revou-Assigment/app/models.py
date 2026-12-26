from app import db

ID_TYPE = db.BigInteger().with_variant(db.Integer, "sqlite")

order_items = db.Table(
    "order_items",
    db.Column("order_id", ID_TYPE, db.ForeignKey("orders.order_id", ondelete="CASCADE"), primary_key=True),
    db.Column("product_id", ID_TYPE, db.ForeignKey("products.product_id", ondelete="RESTRICT"), primary_key=True),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="order_items_quantity_check"),
    db.CheckConstraint("unit_price >= 0", name="order_items_unit_price_check"),
    db.Index("order_items_product_id_idx", "product_id"),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column("user_id", ID_TYPE, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(30))
    role = db.Column(db.String(30), nullable=False, default="customer")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    orders = db.relationship("Order", back_populates="user")
    __table_args__ = (db.CheckConstraint("email = LOWER(email)", name="users_email_lowercase"),)

    def to_dict(self):
        return {"id": self.id, "first_name": self.first_name, "last_name": self.last_name,
                "username": self.username, "email": self.email, "phone": self.phone,
                "role": self.role, "created_at": self.created_at.isoformat() if self.created_at else None}


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(ID_TYPE, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    products = db.relationship("Product", back_populates="category")

    def to_dict(self, include_products=False):
        data = {"id": self.category_id, "name": self.name, "description": self.description,
                "created_at": self.created_at.isoformat() if self.created_at else None}
        if include_products:
            data["products"] = [product.to_dict() for product in self.products]
        return data


class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(ID_TYPE, primary_key=True)
    category_id = db.Column(ID_TYPE, db.ForeignKey("categories.category_id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    sku = db.Column(db.String(40), nullable=False, unique=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, server_default="0")
    is_active = db.Column(db.Boolean, nullable=False, server_default=db.true())
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    category = db.relationship("Category", back_populates="products")
    orders = db.relationship("Order", secondary=order_items, back_populates="products")
    __table_args__ = (
        db.CheckConstraint("price >= 0", name="products_price_check"),
        db.CheckConstraint("stock_quantity >= 0", name="products_stock_quantity_check"),
        db.Index("products_category_id_idx", "category_id"),
    )

    def to_dict(self, include_category=False):
        data = {"id": self.product_id, "category_id": self.category_id, "sku": self.sku,
                "name": self.name, "description": self.description, "price": float(self.price),
                "stock_quantity": self.stock_quantity, "is_active": self.is_active,
                "created_at": self.created_at.isoformat() if self.created_at else None}
        if include_category and self.category:
            data["category"] = {"id": self.category.category_id, "name": self.category.name}
        return data


class Order(db.Model):
    __tablename__ = "orders"

    order_id = db.Column(ID_TYPE, primary_key=True)
    order_number = db.Column(db.String(30), nullable=False, unique=True)
    user_id = db.Column(ID_TYPE, db.ForeignKey("users.user_id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    shipping_address = db.Column(db.Text, nullable=False)
    ordered_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    user = db.relationship("User", back_populates="orders")
    products = db.relationship("Product", secondary=order_items, back_populates="orders")
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'processing', 'shipped', 'delivered', 'cancelled')",
            name="orders_status_check",
        ),
        db.Index("orders_user_id_idx", "user_id"),
        db.Index("orders_ordered_at_idx", db.text("ordered_at DESC")),
    )

    def to_dict(self, include_items=False):
        data = {"id": self.order_id, "order_number": self.order_number, "user_id": self.user_id,
                "status": self.status, "shipping_address": self.shipping_address,
                "ordered_at": self.ordered_at.isoformat() if self.ordered_at else None}
        if include_items:
            data["items"] = [{"product_id": product.product_id, "sku": product.sku,
                              "name": product.name, "quantity": quantity,
                              "unit_price": float(unit_price)}
                             for product, quantity, unit_price in db.session.query(
                                 Product, order_items.c.quantity, order_items.c.unit_price
                             ).join(order_items, Product.product_id == order_items.c.product_id)
                              .filter(order_items.c.order_id == self.order_id).all()]
        return data


def set_password(user, raw_password):
    from werkzeug.security import generate_password_hash

    user.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")


def sample_order_products(order, products):
    """Attach products and the required quantity/price values to an existing order."""
    for product, quantity, unit_price in products:
        db.session.execute(
            order_items.insert().values(
                order_id=order.order_id,
                product_id=product.product_id,
                quantity=quantity,
                unit_price=unit_price,
            )
        )
