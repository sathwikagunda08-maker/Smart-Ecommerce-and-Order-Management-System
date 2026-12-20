# Smart E-Commerce and Order Management System

**Developed by Gunda Sathwika**

A backend application developed using Python, FastAPI, SQLAlchemy, and PostgreSQL to manage products, customers, shopping carts, orders, and user authentication.

## Features

### 1. Authentication and Authorization
- User registration and login.
- JWT-based authentication.
- Password hashing using bcrypt.
- Role-based access control (Admin and Customer).
- Protected API endpoints.

### 2. Product Management
- View available products.
- Add new products (Admin only).
- Update product details (Admin only).
- Delete products (Admin only).

### 3. Customer Management
- Customer registration.
- Store customer information.
- Link customer accounts with user accounts.

### 4. Shopping Cart
- Add products to the cart.
- View cart items.
- Update product quantities.
- Remove products from the cart.
- Calculate total cart amount.
- Validate product stock.

### 5. Order Management
- Create customer orders.
- Checkout shopping carts.
- Automatically calculate order totals.
- Update product stock during checkout.
- Track order status.
- Restrict customers to their own orders.
- Allow administrators to manage orders.

## Technologies Used

- **Programming Language:** Python
- **Backend Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Authentication:** JWT
- **Password Security:** Passlib and bcrypt
- **API Testing:** Swagger UI
- **IDE:** Visual Studio Code

## Project Structure

```text
Smart_Ecommerce_and_Order_Management_System/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── products.py
│   ├── customers.py
│   ├── orders.py
│   ├── cart.py
│   └── auth.py
│
├── venv/
├── .env
├── requirements.txt
└── README.md
```

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Smart_Ecommerce_and_Order_Management_System
```

### Step 2: Create Virtual Environment

```cmd
python -m venv venv
```

### Step 3: Activate Virtual Environment

```cmd
venv\Scripts\activate
```

### Step 4: Install Dependencies

```cmd
pip install -r requirements.txt
```

### Step 5: Configure PostgreSQL

Create a PostgreSQL database named:

```text
ecommerce_db
```

Create a `.env` file in the project root:

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_db
SECRET_KEY=your_secure_secret_key
```

Replace the placeholders with your own credentials. Never upload your `.env` file or database password to GitHub.

### Step 6: Run the Application

```cmd
uvicorn app.main:app --reload
```

The application runs at:

http://127.0.0.1:8000

## API Documentation

FastAPI provides interactive API documentation through Swagger UI.

Open the following URL:

http://127.0.0.1:8000/docs

You can explore and test the API endpoints directly through Swagger UI.

## Security Features

- JWT access-token authentication.
- Password hashing.
- Role-based authorization.
- Admin-only product management.
- Customer ownership validation for carts and orders.
- Product stock validation during checkout.

## Future Enhancements

- Payment gateway integration.
- Automated unit and integration testing.
- Docker containerization.
- Cloud deployment.
- Enhanced order tracking.

## Author

**Gunda Sathwika**

Python Backend Developer

**Technologies:** Python | FastAPI | SQLAlchemy | PostgreSQL | JWT Authentication