
# SkinNova – Skincare E-Commerce Platform

SkinNova is a skincare e-commerce web application developed using Flask and PostgreSQL. The platform allows customers to explore skincare products, assess their skin type, discover suitable products, and manage their shopping experience.

It also provides an administrative dashboard to manage products, customers, orders, allergies, skincare recommendations, and promotional coupons.

---

## Features

### Customer Module

- User registration and login
- Skin assessment quiz
- Skin type identification
- Personalized skincare recommendations
- Browse skincare products
- View product details
- Add products to wishlist
- Shopping cart management
- Update product quantities and remove items
- Apply and remove coupon codes
- Automatic discount calculation
- Checkout and order placement
- Order confirmation
- Order history and order details

### Admin Module

- Secure admin login
- Admin dashboard
- Product management (Add, Edit, Delete)
- Customer management
- Order management
- Update order status
- Skin assessment management
- Allergy management
- User allergy management
- Skincare recommendation management
- Coupon management:
  - Create new coupon codes
  - Edit existing coupons
  - Activate or deactivate coupons
  - Delete coupons
  - Configure percentage and fixed discounts
  - Set minimum order amounts
  - Set maximum discount limits
  - Configure coupon expiry dates
  - Restrict coupons to first-time customers

---

## Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL |
| Frontend | HTML, CSS, JavaScript |
| Template Engine | Jinja2 |
| Database Connectivity | psycopg2 |
| Version Control | Git, GitHub |
| Development Environment | Visual Studio Code |

---

## Project Structure

```text
SkinNova/
│
├── database/
│   ├── __init__.py
│   ├── db.py
│   └── schema.sql
│
├── routes/
│   ├── admin.py
│   ├── cart.py
│   ├── orders.py
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│   ├── admin/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   └── coupons.html
│   ├── cart.html
│   ├── checkout.html
│   ├── order_confirmation.html
│   └── ...
│
├── app.py
├── requirements.txt
└── README.md
```

---

## Database Structure

SkinNova uses PostgreSQL as its relational database.

**Database Name:** `skinnova_db`

The project currently contains 11 tables:

| Table | Description |
|---|---|
| `users` | Stores customer and administrator account information. |
| `products` | Stores skincare product information, prices, categories and stock. |
| `cart` | Stores products added to customers' shopping carts. |
| `wishlist` | Stores products saved by customers. |
| `orders` | Stores customer orders, order totals, status and coupon discount information. |
| `order_items` | Stores individual products and quantities associated with orders. |
| `skin_assessments` | Stores customers' skin assessment results. |
| `allergies` | Stores allergy information. |
| `user_allergies` | Connects users with their recorded allergies. |
| `coupons` | Stores promotional coupon codes and their discount conditions. |
| `alembic_version` | Tracks the database migration version. |

### Database Schema File

The `database/schema.sql` file contains the database structure, including:

- Table definitions
- Columns and data types
- Primary keys and foreign keys
- Constraints
- Sequences and default values

### Setting Up the Database

**1. Create the PostgreSQL database**

```sql
CREATE DATABASE skinnova_db;
```

**2. Import the database schema**

Run this command from the project root:

```bash
psql -U postgres -d skinnova_db -f database/schema.sql
```

Alternatively, open `schema.sql` in pgAdmin and execute it in the newly created database.

**3. Configure the database connection**

Update the PostgreSQL connection settings in `database/db.py` according to your local database configuration.

Do not upload database passwords or other sensitive credentials to GitHub.

---

## Coupon Management System

SkinNova includes a coupon management system that allows administrators to create and manage promotional discounts.

### Supported Discount Types

**1. Percentage Discount**

Calculates a percentage discount based on the order subtotal.

**2. Fixed Discount**

Deducts a fixed amount from the order subtotal.

### Coupon Conditions

- Minimum order value
- Maximum discount limit
- Coupon expiry date
- First-order-only restriction
- Active or inactive status

### Sample Coupon Codes

The following sample coupon codes can be added to the database:

| Coupon Code | Discount | Minimum Order | Maximum Discount | Eligibility |
|---|---:|---:|---:|---|
| `WELCOME10` | 10% | ₹0 | ₹200 | First order only |
| `SKIN15` | 15% | ₹999 | ₹300 | All eligible orders |
| `GLOW100` | ₹100 | ₹799 | Not applicable | All eligible orders |

### Insert Sample Coupons

After importing `schema.sql`, execute the following SQL query in pgAdmin:

```sql
INSERT INTO coupons
    (code, discount_type, discount_value, minimum_order,
     max_discount, first_order_only, is_active)
VALUES
    ('WELCOME10', 'percentage', 10, 0, 200, TRUE, TRUE),
    ('SKIN15', 'percentage', 15, 999, 300, FALSE, TRUE),
    ('GLOW100', 'fixed', 100, 799, NULL, FALSE, TRUE)
ON CONFLICT (code) DO NOTHING;
```

The administrator can create additional coupons through the Admin Dashboard without manually inserting database records.

---

## Installation and Setup

Follow these steps to run SkinNova locally.

### 1. Clone the Repository

```bash
git clone https://github.com/palaknakrani5/SkinNova.git
```

Navigate to the project directory:

```bash
cd SkinNova
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure PostgreSQL

- Install and start PostgreSQL.
- Create a database named `skinnova_db`.
- Import `database/schema.sql`.
- Insert the sample coupon codes using the SQL query above.
- Configure the database credentials in `database/db.py`.

### 6. Run the Application

```bash
python app.py
```

Open the local URL displayed in the terminal to access SkinNova.

---

## Future Enhancements

- Online payment gateway integration
- Improved skincare recommendation engine
- Advanced product search and filtering
- Customer product reviews and ratings
- Enhanced inventory management
- Email notifications for orders
- Advanced sales and customer analytics

---

## Contributors

Developed as an academic project.

## License

This project is intended for educational and learning purposes.
