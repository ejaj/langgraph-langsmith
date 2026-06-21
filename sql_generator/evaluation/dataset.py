"""
SQL Generator Dataset
=====================
What: 30 real test cases for SQL generator evaluation
Why: Foundation for evaluation system
When: Used by experiment.py to evaluate the agent

Schema used:
    users (id, name, email, age, created_at)
    orders (id, user_id, product, amount, status, created_at)
    products (id, name, price, stock, category)
"""

SCHEMA = """
users (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    age INT,
    created_at TIMESTAMP
)

orders (
    id INT PRIMARY KEY,
    user_id INT FOREIGN KEY REFERENCES users(id),
    product VARCHAR(100),
    amount DECIMAL(10,2),
    status VARCHAR(20),
    created_at TIMESTAMP
)

products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2),
    stock INT,
    category VARCHAR(50)
)
"""

TEST_CASES = [
    # ============================================================
    # SIMPLE SELECT QUERIES
    # ============================================================
    {
        "description": "Get all users",
        "expected_keywords": ["SELECT", "FROM", "users"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get all products",
        "expected_keywords": ["SELECT", "FROM", "products"],
        "expected_tables": ["products"],
    },
    {
        "description": "Get all orders",
        "expected_keywords": ["SELECT", "FROM", "orders"],
        "expected_tables": ["orders"],
    },
    # ============================================================
    # WHERE CLAUSE QUERIES
    # ============================================================
    {
        "description": "Get all users over 18 years old",
        "expected_keywords": ["SELECT", "users", "age", "18"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get all pending orders",
        "expected_keywords": ["SELECT", "orders", "status", "pending"],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get all products with price less than 100",
        "expected_keywords": ["SELECT", "products", "price", "100"],
        "expected_tables": ["products"],
    },
    {
        "description": "Get all users with gmail email addresses",
        "expected_keywords": ["SELECT", "users", "email", "gmail"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get all products with stock less than 10",
        "expected_keywords": ["SELECT", "products", "stock", "10"],
        "expected_tables": ["products"],
    },
    {
        "description": "Get all completed orders",
        "expected_keywords": ["SELECT", "orders", "status", "completed"],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get all products in electronics category",
        "expected_keywords": ["SELECT", "products", "category", "electronics"],
        "expected_tables": ["products"],
    },
    # ============================================================
    # ORDER BY QUERIES
    # ============================================================
    {
        "description": "Get all products sorted by price from lowest to highest",
        "expected_keywords": ["SELECT", "products", "price", "ORDER BY", "ASC"],
        "expected_tables": ["products"],
    },
    {
        "description": "Get all users sorted by name alphabetically",
        "expected_keywords": ["SELECT", "users", "name", "ORDER BY"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get all orders sorted by amount from highest to lowest",
        "expected_keywords": ["SELECT", "orders", "amount", "ORDER BY", "DESC"],
        "expected_tables": ["orders"],
    },
    # ============================================================
    # LIMIT QUERIES
    # ============================================================
    {
        "description": "Get top 5 most expensive products",
        "expected_keywords": [
            "SELECT",
            "products",
            "price",
            "ORDER BY",
            "DESC",
            "LIMIT",
            "5",
        ],
        "expected_tables": ["products"],
    },
    {
        "description": "Get the 10 most recent orders",
        "expected_keywords": [
            "SELECT",
            "orders",
            "created_at",
            "ORDER BY",
            "DESC",
            "LIMIT",
            "10",
        ],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get top 3 oldest users",
        "expected_keywords": [
            "SELECT",
            "users",
            "age",
            "ORDER BY",
            "DESC",
            "LIMIT",
            "3",
        ],
        "expected_tables": ["users"],
    },
    # ============================================================
    # JOIN QUERIES
    # ============================================================
    {
        "description": "Get all users with their orders",
        "expected_keywords": ["SELECT", "users", "orders", "JOIN", "user_id"],
        "expected_tables": ["users", "orders"],
    },
    {
        "description": "Get all users who have placed orders",
        "expected_keywords": ["SELECT", "users", "orders", "JOIN"],
        "expected_tables": ["users", "orders"],
    },
    {
        "description": "Get user names and their total order amounts",
        "expected_keywords": ["SELECT", "users", "orders", "JOIN", "SUM", "amount"],
        "expected_tables": ["users", "orders"],
    },
    {
        "description": "Get all orders with user email",
        "expected_keywords": ["SELECT", "orders", "users", "JOIN", "email"],
        "expected_tables": ["users", "orders"],
    },
    # ============================================================
    # AGGREGATE QUERIES
    # ============================================================
    {
        "description": "Get total number of users",
        "expected_keywords": ["SELECT", "COUNT", "users"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get average product price",
        "expected_keywords": ["SELECT", "AVG", "price", "products"],
        "expected_tables": ["products"],
    },
    {
        "description": "Get total revenue from all orders",
        "expected_keywords": ["SELECT", "SUM", "amount", "orders"],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get number of orders per user",
        "expected_keywords": ["SELECT", "COUNT", "orders", "user_id", "GROUP BY"],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get total stock value per category",
        "expected_keywords": [
            "SELECT",
            "SUM",
            "stock",
            "category",
            "GROUP BY",
            "products",
        ],
        "expected_tables": ["products"],
    },
    # ============================================================
    # COMPLEX QUERIES
    # ============================================================
    {
        "description": "Get users who have spent more than 1000 in total",
        "expected_keywords": [
            "SELECT",
            "users",
            "orders",
            "JOIN",
            "SUM",
            "amount",
            "HAVING",
            "1000",
        ],
        "expected_tables": ["users", "orders"],
    },
    {
        "description": "Get users who have never placed an order",
        "expected_keywords": ["SELECT", "users", "orders", "LEFT JOIN", "NULL"],
        "expected_tables": ["users", "orders"],
    },
    {
        "description": "Get most popular product category by number of orders",
        "expected_keywords": [
            "SELECT",
            "COUNT",
            "orders",
            "GROUP BY",
            "ORDER BY",
            "DESC",
            "LIMIT",
        ],
        "expected_tables": ["orders"],
    },
    {
        "description": "Get users registered in the last 30 days",
        "expected_keywords": ["SELECT", "users", "created_at"],
        "expected_tables": ["users"],
    },
    {
        "description": "Get products that are out of stock",
        "expected_keywords": ["SELECT", "products", "stock", "0"],
        "expected_tables": ["products"],
    },
]
