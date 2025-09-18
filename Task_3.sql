DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    name VARCHAR(50),
    city VARCHAR(50)
);

INSERT INTO customers (customer_id, name, city) VALUES
(1, 'Alice', 'London'),
(2, 'Bob', 'Paris'),
(3, 'Carol', 'London');

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT,
    amount DECIMAL(10,2),
    status VARCHAR(20),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

INSERT INTO orders (order_id, customer_id, amount, status) VALUES
(101, 1, 120, 'shipped'),
(102, 2, 90, 'pending'),
(103, 1, 250, 'shipped'),
(104, 3, 300, 'Shipped');

SELECT 
    c.name,
    c.city,
    SUM(o.amount) AS total_shipped_amount
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE LOWER(o.status) = 'shipped'  
GROUP BY c.name, c.city
HAVING SUM(o.amount) > 200
ORDER BY total_shipped_amount DESC;