CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books_sandbox;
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
    price DECIMAL(8,2) NOT NULL DEFAULT 299.00,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel');

INSERT INTO books (title, published_year, isbn, price, status, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 250.00, 'unrated', 1),
    ('The Guide', 1958, '978-0143414988', 300.00, 'unrated', 1),
    ('1984', 1949, '978-0451524935', 350.00, 'unrated', 2),
    ('Nexus', 2024, '978-0593734223', 699.00, 'unrated', 3),
    ('Old Pamphlet', 1920, '978-0000000099', 100.00, 'unrated', 2);

-- ============================================================================
-- TASK 1: UPDATE with SELECT-first safety habit (BEFORE and AFTER every time)
-- ============================================================================

-- Update 1: Single-row price change
-- BEFORE:
SELECT id, title, price FROM books WHERE id = 1;
-- -> id=1, title='Malgudi Days', price=250.00
UPDATE books SET price = 275.00 WHERE id = 1;
-- AFTER:
SELECT id, title, price FROM books WHERE id = 1;
-- -> id=1, title='Malgudi Days', price=275.00

-- Update 2: Multi-column update on one row
-- BEFORE:
SELECT id, title, price, status FROM books WHERE id = 4;
-- -> id=4, title='Nexus', price=699.00, status='unrated'
UPDATE books SET price = 649.00, status = 'featured' WHERE id = 4;
-- AFTER:
SELECT id, title, price, status FROM books WHERE id = 4;
-- -> id=4, title='Nexus', price=649.00, status='featured'

-- Update 3: Batch update affecting several rows via WHERE
-- BEFORE:
SELECT id, title, price, author_id FROM books WHERE author_id = 1;
-- -> id=1 (275.00), id=2 (300.00)
UPDATE books SET price = price + 25.00 WHERE author_id = 1;
-- AFTER:
SELECT id, title, price, author_id FROM books WHERE author_id = 1;
-- -> id=1 (300.00), id=2 (325.00)

-- Cautionary no-WHERE / WHERE 1=1 test on a disposable sandbox copy ONLY:
CREATE TABLE books_sandbox LIKE books;
INSERT INTO books_sandbox SELECT * FROM books;
UPDATE books_sandbox SET price = 0.00 WHERE 1=1;
-- -> Query OK, 5 rows affected (every single row's price wiped to 0.00!)
DROP TABLE books_sandbox;

-- ============================================================================
-- TASK 2: DELETE and Foreign Keys
-- ============================================================================

-- 1. SELECT-then-DELETE rows matching WHERE condition
-- BEFORE:
SELECT id, title, published_year FROM books WHERE published_year < 1930;
-- -> id=5, title='Old Pamphlet', published_year=1920
DELETE FROM books WHERE published_year < 1930;
-- AFTER:
SELECT id, title, published_year FROM books WHERE published_year < 1930;
-- -> Empty set (0.00 sec)

-- 2. Attempt to DELETE parent author with child books (ON DELETE RESTRICT)
SELECT id, title, author_id FROM books WHERE author_id = 1;
-- -> 2 books exist for author_id = 1 ('Malgudi Days', 'The Guide')
-- DELETE FROM authors WHERE id = 1;
-- -> ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)
-- Confirm child rows survived untouched:
SELECT id, title, author_id FROM books WHERE author_id = 1;
-- -> Both books for author_id = 1 remain intact.

-- Stretch: Single UPDATE with CASE expression setting different statuses per row
-- BEFORE:
SELECT id, title, published_year, status FROM books;
UPDATE books
SET status = CASE
    WHEN published_year < 2000 THEN 'classic'
    ELSE 'modern'
END;
-- AFTER:
SELECT id, title, published_year, status FROM books;
-- -> 1943, 1958, 1949 become 'classic'; 2024 becomes 'modern'

-- Reflection (The SELECT-first safety habit):
-- Before writing any UPDATE or DELETE, I will always write `SELECT * FROM table WHERE ...`
-- first, run it to inspect the exact row count and primary keys matched, and only then
-- replace `SELECT *` with `UPDATE ... SET ...` or `DELETE` while keeping the identical `WHERE` clause.
