# SkinNova – Skincare E-Commerce Platform

SkinNova is a full-stack skincare e-commerce web application built using Python, Flask, and PostgreSQL. It enables users to explore skincare products, assess their skin type through an interactive quiz, receive personalized product recommendations, and manage their shopping experience.

The application also includes an administrative dashboard for managing products, customers, orders, allergies, recommendations, and promotional coupons.

## Features

### Customer Module
- User registration, login, and authentication
- Interactive skin assessment quiz
- Skin type identification
- Personalized skincare recommendations
- Product browsing and detailed product information
- Wishlist management
- Shopping cart and quantity management
- Coupon application and discount calculation
- Checkout and order placement
- Order confirmation and order history
- User profile and allergy management

### Admin Module
- Admin authentication and dashboard
- Product management (Add, Edit, Delete)
- Customer management
- Order management and status updates
- Skin assessment management
- Allergy and user allergy management
- Skincare recommendation management
- Coupon creation and management
- Percentage and fixed discount configuration
- Coupon expiry and eligibility restrictions

## Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL |
| Frontend | HTML, CSS, JavaScript |
| Template Engine | Jinja2 |
| Database Connectivity | psycopg2 |
| Version Control | Git, GitHub |

## Project Structure

```text
SkinNova/
├── database/
│   ├── __init__.py
│   ├── db.py
│   └── schema.sql
├── routes/
│   ├── admin.py
│   ├── auth.py
│   ├── cart.py
│   ├── orders.py
│   ├── products.py
│   ├── profile.py
│   ├── quiz.py
│   └── wishlist.py
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
├── app.py
├── requirements.txt
├── schema.sql
├── products_data.sql
└── README.md
```

## Database

SkinNova uses PostgreSQL for relational data storage.

The database includes tables for:
- Users and products
- Shopping carts and wishlists
- Orders and order items
- Skin assessments
- Allergies and user allergies
- Promotional coupons

The database schema is available in `database/schema.sql`.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mahi-1112/SkinNova.git
cd SkinNova
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure PostgreSQL

- Install and start PostgreSQL.
- Create a database named `skinnova_db`.
- Import the schema from `database/schema.sql`.
- Configure your local database connection settings in `database/db.py` as required.
- Add the required product and sample data if needed.

Never publish database passwords, API keys, or other sensitive credentials.

### 6. Run the application

```bash
python app.py
```

Open the local URL displayed in your terminal.

## Future Enhancements

- Online payment gateway integration
- Improved skincare recommendation engine
- Advanced product search and filtering
- Customer product reviews and ratings
- Inventory management improvements
- Email notifications
- Sales and customer analytics

## Contributors

This project was developed collaboratively by Mahi Rana and a project collaborator.

This repository is maintained by Mahi Rana. Contributions from the original collaboration are acknowledged.

## License

This project is intended for educational and learning purposes.