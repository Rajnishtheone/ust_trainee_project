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
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

-- 1. Insert 3 authors individually
INSERT INTO authors (name, country) VALUES ('R. K. Narayan', 'India');
INSERT INTO authors (name, country) VALUES ('George Orwell', 'United Kingdom');
INSERT INTO authors (name, country) VALUES ('Yuval Noah Harari', 'Israel');

-- 2. Insert 5 books in ONE multi-row statement
INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1),
    ('The Guide', 1958, '978-0143414988', 1),
    ('1984', 1949, '978-0451524935', 2),
    ('Nexus', 2024, '978-0593734223', 3),
    ('Unstoppable Us', 2022, '978-0593643464', 3);

-- 3a. SELECT with all columns explicitly named
SELECT id, title, published_year, isbn, author_id FROM books;

-- 3b. SELECT with computed / aliased column
SELECT title, published_year, published_year > 2020 AS is_recent FROM books;

-- 3c. SELECT with DISTINCT on a column containing repeated values
SELECT DISTINCT author_id FROM books;

-- 4. Create books_shortlist and populate via INSERT ... SELECT for books after 2020
CREATE TABLE books_shortlist LIKE books;

INSERT INTO books_shortlist
SELECT * FROM books WHERE published_year > 2020;

SELECT id, title, published_year, isbn, author_id FROM books_shortlist;

-- Stretch: Omitting column list on INSERT after adding a new column
ALTER TABLE books ADD COLUMN genre VARCHAR(50) DEFAULT NULL;

-- Deliberate error when omitting column names (commented out so script runs cleanly):
-- INSERT INTO books VALUES (6, 'Animal Farm', 1945, '978-0451526342', 2);
-- -> ERROR 1136 (21S01): Column count doesn't match value count at row 1

-- Reflection (Multi-row INSERT vs 5 separate INSERTs):
-- Five separate INSERT statements require 5 separate client-server network round trips,
-- 5 SQL parse/plan cycles, and 5 individual auto-commit transaction flushes to disk,
-- whereas a single multi-row INSERT executes all 5 rows in one round trip and one transaction.
