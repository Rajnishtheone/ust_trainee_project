CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS books_shortlist;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    price DECIMAL(8,2) NOT NULL,
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel'),
    ('Arundhati Roy', 'India');

INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 250.00, 1),
    ('The Guide', 1958, '978-0143414988', 300.00, 1),
    ('1984', 1949, '978-0451524935', 350.00, 2),
    ('Animal Farm', 1945, '978-0451526342', 220.00, 2),
    ('Nexus', 2024, '978-0593734223', 699.00, 3),
    ('The God of Small Things', 1997, '978-0812979657', 420.00, 4);

-- 1. Scalar subquery: books priced above the overall average price
SELECT id, title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;

-- 2. Table subquery with IN: books written by authors from India
SELECT id, title, price, author_id
FROM books
WHERE author_id IN (
    SELECT id FROM authors WHERE country = 'India'
)
ORDER BY id ASC;

-- 3. SELECT-list subquery: every book's price alongside the overall average price
SELECT
    id,
    title,
    price,
    (SELECT ROUND(AVG(price), 2) FROM books) AS overall_avg_price
FROM books
ORDER BY id ASC;

-- 4. Derived table (FROM-clause subquery, aliased): average price per author > 300.00
SELECT
    author_avg.author_id,
    author_avg.avg_price
FROM (
    SELECT author_id, ROUND(AVG(price), 2) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_avg
WHERE author_avg.avg_price > 300.00
ORDER BY author_avg.avg_price DESC;

-- Stretch: Equivalent INNER JOIN for item 2 (books by authors from India)
SELECT
    b.id,
    b.title,
    b.price,
    b.author_id
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id
WHERE a.country = 'India'
ORDER BY b.id ASC;
-- Comparison comment:
-- Both queries return the exact same 3 rows ('Malgudi Days', 'The Guide', 'The God of Small Things').
-- Because `authors.id` is a PRIMARY KEY, each book matches at most one author so no duplicate
-- rows are created; without an explicit ORDER BY, row order is not guaranteed in either version.

-- Reflection (Why MySQL refuses an unaliased derived table):
-- Unaliased test (commented out so script runs cleanly):
-- SELECT author_id, avg_price FROM (SELECT author_id, AVG(price) AS avg_price FROM books GROUP BY author_id) WHERE avg_price > 300;
-- -> ERROR 1248 (42000): Every derived table must have its own alias
-- Explanation: A derived table is a temporary query result acting as a virtual table in FROM,
-- so SQL requires an alias name to reference its columns and resolve scope in the outer query.
