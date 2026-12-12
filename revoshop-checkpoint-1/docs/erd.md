# RevoShop ERD

Diagram berikut menunjukkan tabel, kolom, primary key (`PK`), dan foreign key (`FK`).

```mermaid
erDiagram
    users ||--o{ orders : places
    categories ||--o{ products : contains
    orders ||--|{ order_items : includes
    products ||--o{ order_items : appears_in

    users {
        bigint user_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        text password_hash
        varchar phone
        timestamptz created_at
    }
    categories {
        bigint category_id PK
        varchar name UK
        text description
        timestamptz created_at
    }
    products {
        bigint product_id PK
        bigint category_id FK
        varchar sku UK
        varchar name
        text description
        numeric price
        integer stock_quantity
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }
    orders {
        bigint order_id PK
        varchar order_number UK
        bigint user_id FK
        varchar status
        text shipping_address
        timestamptz ordered_at
    }
    order_items {
        bigint order_id PK, FK
        bigint product_id PK, FK
        integer quantity
        numeric unit_price
    }
```

`order_items` memakai primary key gabungan (`order_id`, `product_id`), jadi produk yang sama dicatat satu baris per pesanan. `unit_price` menyimpan harga ketika dibeli.
