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
    ('Yuval Noah Harari', 'Israel');

INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 250.00, 1),
    ('The Guide', 1958, '978-0143414988', 300.00, 1),
    ('1984', 1949, '978-0451524935', 350.00, 2),
    ('Animal Farm', 1945, '978-0451526342', 220.00, 2),
    ('Nexus', 2024, '978-0593734223', 699.00, 3),
    ('Unstoppable Us', 2022, '978-0593643464', 499.00, 3);

-- ============================================================================
-- 1. Correlated subquery: books priced above their OWN author's average price
-- ============================================================================
SELECT
    outer_b.id,
    outer_b.title,
    outer_b.price,
    outer_b.author_id
FROM books AS outer_b
WHERE outer_b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = outer_b.author_id
)
ORDER BY outer_b.id ASC;
-- Returns: 'The Guide' (300 > 275), '1984' (350 > 285), 'Nexus' (699 > 599)

-- ============================================================================
-- 2. Equivalent derived-table JOIN (Section 5 technique) — identical row set
-- ============================================================================
SELECT
    b.id,
    b.title,
    b.price,
    b.author_id
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS author_avg_price
    FROM books
    GROUP BY author_id
) AS author_stats ON b.author_id = author_stats.author_id
WHERE b.price > author_stats.author_avg_price
ORDER BY b.id ASC;
-- Returns the exact same 3 rows: 'The Guide', '1984', 'Nexus'.

-- ============================================================================
-- 3. Second correlated subquery: the newest book (latest published_year) per author
-- ============================================================================
SELECT
    outer_b.id,
    outer_b.title,
    outer_b.published_year,
    outer_b.author_id
FROM books AS outer_b
WHERE outer_b.published_year = (
    SELECT MAX(inner_b.published_year)
    FROM books AS inner_b
    WHERE inner_b.author_id = outer_b.author_id
)
ORDER BY outer_b.id ASC;
-- Explanation:
-- Unlike a plain scalar subquery that computes one global `MAX(published_year)` across the entire
-- table, `WHERE inner_b.author_id = outer_b.author_id` ties the inner query to the current outer
-- book row so each author's latest publication year is evaluated separately.

-- ============================================================================
-- Stretch: Compare execution plans of Task 1 (correlated) vs Task 2 (derived JOIN)
-- ============================================================================
EXPLAIN SELECT outer_b.id, outer_b.title, outer_b.price, outer_b.author_id
FROM books AS outer_b
WHERE outer_b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = outer_b.author_id
);

EXPLAIN SELECT b.id, b.title, b.price, b.author_id
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS author_avg_price
    FROM books
    GROUP BY author_id
) AS author_stats ON b.author_id = author_stats.author_id
WHERE b.price > author_stats.author_avg_price;
-- Performance comment:
-- On this 6-row practice table both queries finish in ~0.00 sec, so wall-clock time is
-- indistinguishable; however, EXPLAIN shows Task 1 uses a `DEPENDENT SUBQUERY` (re-evaluated
-- per outer row), whereas Task 2 materializes `<derived2>` once via `GROUP BY` and joins it.

-- Reflection (Why Task 1's subquery cannot run once in isolation):
-- The inner query filters `inner_b.author_id = outer_b.author_id`, borrowing `outer_b.author_id`
-- from whichever book row the outer query is currently checking; because different outer books
-- belong to different authors with different average prices, the inner threshold changes per row.
