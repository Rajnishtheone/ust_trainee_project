CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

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
    author_id INT NOT NULL,
    award VARCHAR(100) DEFAULT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel');

INSERT INTO books (title, published_year, isbn, author_id, award) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1, NULL),
    ('The Guide', 1958, '978-0143414988', 1, 'Sahitya Akademi Award'),
    ('1984', 1949, '978-0451524935', 2, 'Prometheus Hall of Fame'),
    ('Nexus', 2024, '978-0593734223', 3, NULL),
    ('The Tiger Claw', 2018, '978-0143440001', 1, NULL);

-- 1. Comparison filter
SELECT id, title, published_year FROM books WHERE published_year > 2015;

-- 2. BETWEEN filter
SELECT id, title, published_year FROM books WHERE published_year BETWEEN 1940 AND 2018;

-- 3. IN filter
SELECT id, title, author_id FROM books WHERE author_id IN (1, 2, 3);

-- 4. LIKE filter
SELECT id, title FROM books WHERE title LIKE 'T%';

-- 5. NULL comparison trap vs IS NULL:
-- Wrong (returns 0 rows even though NULLs exist):
-- SELECT id, title, award FROM books WHERE award = NULL;
-- -> Empty set (0.00 sec)
-- Correct:
SELECT id, title, award FROM books WHERE award IS NULL;
-- -> Returns: Malgudi Days, Nexus, The Tiger Claw

-- 6. Combined AND / OR filter with parentheses
SELECT id, title, author_id, published_year
FROM books
WHERE author_id = 1 AND (published_year > 2015 OR title LIKE 'M%');

-- Stretch: Combining BETWEEN, IN, and LIKE with explicit parentheses
SELECT id, title, author_id, published_year
FROM books
WHERE (published_year BETWEEN 1940 AND 2025)
  AND (author_id IN (1, 2) OR title LIKE 'N%');
-- Explanation: Removing the parentheses around `(author_id IN (1, 2) OR title LIKE 'N%')`
-- changes the logic because `AND` has higher precedence than `OR` in SQL—MySQL would evaluate
-- `(published_year BETWEEN 1940 AND 2025 AND author_id IN (1, 2)) OR title LIKE 'N%'`,
-- matching any book starting with 'N' regardless of its publication year.

-- Reflection (Translating SQL WHERE back to Day 18 Python):
-- `WHERE published_year > 2015` in Day 18 Python would be:
-- `[b for b in books if b['published_year'] > 2015]`
-- SQL's `WHERE` reads closer to plain English and filters rows inside the database engine
-- before transferring any data over the network to Python.
