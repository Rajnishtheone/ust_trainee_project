CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

-- Type justification:
-- 1. authors.name uses VARCHAR(100) because human names have a realistic upper length.
-- 2. books.title uses VARCHAR(200) instead of TEXT so titles stay bounded and index-friendly.
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    author_id INT NOT NULL,
    rating DECIMAL(4,2) DEFAULT NULL
);

DESCRIBE authors;
DESCRIBE books;

-- DESCRIBE outputs:
-- authors: id (int, PRI, auto_increment), name (varchar(100), NO), country (varchar(80), NO)
-- books: id (int, PRI, auto_increment), title (varchar(200), NO), published_year (int, NO), isbn (varchar(20), NO), author_id (int, NO), rating (decimal(4,2), YES)

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1, 8.75),
    ('The Guide', 1958, '978-0143414988', 1, 8.50),
    ('1984', 1949, '978-0451524935', 2, 9.10);

SELECT * FROM authors;
SELECT * FROM books;

-- Stretch (DECIMAL vs FLOAT):
-- DECIMAL(4,2) stores exact base-10 digits (e.g., 8.75), whereas FLOAT uses binary
-- floating-point approximations that can introduce tiny rounding inaccuracies.

-- Reflection (VARCHAR(n) overflow in MySQL vs Python):
-- In MySQL 8.4 (with default strict SQL mode), inserting a string longer than `n`
-- raises `ERROR 1406 (22001): Data too long for column` and rejects the row completely.
-- In contrast, Python `str` objects grow dynamically to any length in memory.
