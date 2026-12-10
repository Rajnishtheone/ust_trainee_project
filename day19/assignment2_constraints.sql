USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    price DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    discount_price DECIMAL(8,2) DEFAULT NULL,
    author_id INT NOT NULL,
    CONSTRAINT chk_published_year CHECK (published_year BETWEEN 1450 AND 2100),
    -- Stretch: two-column CHECK constraint
    CONSTRAINT chk_discount_price CHECK (discount_price IS NULL OR discount_price < price)
);

-- Deliberate constraint violations tested in MySQL Workbench (commented out so file runs cleanly):
-- 1. UNIQUE violation:
--    INSERT INTO books (title, published_year, isbn, author_id) VALUES ('Duplicate Book', 1950, '978-0143039655', 1);
--    -> ERROR 1062 (23000): Duplicate entry '978-0143039655' for key 'books.isbn'
--
-- 2. NOT NULL violation:
--    INSERT INTO books (title, published_year, isbn, author_id) VALUES (NULL, 1950, '978-0000000001', 1);
--    -> ERROR 1048 (23000): Column 'title' cannot be null
--
-- 3. CHECK violation (published_year out of 1450-2100):
--    INSERT INTO books (title, published_year, isbn, author_id) VALUES ('Old Manuscript', 1200, '978-0000000002', 1);
--    -> ERROR 3819 (HY000): Check constraint 'chk_published_year' is violated.
--
-- 4. Stretch two-column CHECK violation (discount_price >= price):
--    INSERT INTO books (title, published_year, isbn, price, discount_price, author_id) VALUES ('Bad Discount', 2000, '978-0000000003', 500.00, 600.00, 1);
--    -> ERROR 3819 (HY000): Check constraint 'chk_discount_price' is violated.

-- Valid insert omitting `status` to verify DEFAULT 'unrated'
INSERT INTO books (title, published_year, isbn, price, discount_price, author_id)
VALUES ('Malgudi Days', 1943, '978-0143039655', 399.00, 299.00, 1);

SELECT id, title, published_year, isbn, status, price, discount_price FROM books;

-- Reflection (Why both Python validation and MySQL CHECK constraints matter):
-- Python validation gives API clients fast, friendly 400 error messages before hitting
-- the database, while MySQL CHECK constraints protect data integrity when rows are
-- inserted or updated from outside the Flask app (such as migration scripts, admin SQL
-- consoles, or another microservice).
