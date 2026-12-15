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
    price DECIMAL(8,2) NOT NULL DEFAULT 299.00,
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, price, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 250.00, 1),
    ('The Guide', 1958, '978-0143414988', 300.00, 1),
    ('1984', 1949, '978-0451524935', 350.00, 2);

-- ============================================================================
-- 1. Transaction 1: Insert a new author AND their first book atomically
-- ============================================================================
START TRANSACTION;

INSERT INTO authors (name, country) VALUES ('Yuval Noah Harari', 'Israel');
INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Sapiens', 2011, '978-0062316097', 599.00, LAST_INSERT_ID());

-- Verify both rows inside the transaction BEFORE committing:
SELECT id, name, country FROM authors WHERE name = 'Yuval Noah Harari';
-- -> id=3, name='Yuval Noah Harari', country='Israel'
SELECT id, title, price, author_id FROM books WHERE isbn = '978-0062316097';
-- -> id=4, title='Sapiens', price=599.00, author_id=3

COMMIT;

-- ============================================================================
-- 2. Transaction 2: Batch UPDATE verified inside transaction, then ROLLED BACK
-- ============================================================================
-- Baseline before transaction:
SELECT id, title, price FROM books ORDER BY id ASC;
-- -> id=1 (250.00), id=2 (300.00), id=3 (350.00), id=4 (599.00)

START TRANSACTION;

UPDATE books SET price = price + 100.00 WHERE author_id = 1;

-- Verify inside transaction (before ROLLBACK):
SELECT id, title, price FROM books WHERE author_id = 1 ORDER BY id ASC;
-- -> id=1 (350.00), id=2 (400.00)

ROLLBACK;

-- Verify AFTER ROLLBACK (original prices restored):
SELECT id, title, price FROM books WHERE author_id = 1 ORDER BY id ASC;
-- -> id=1 (250.00), id=2 (300.00)

-- ============================================================================
-- Stretch: Multi-insert transaction where the 3rd statement violates a constraint
-- ============================================================================
START TRANSACTION;
INSERT INTO authors (name, country) VALUES ('Arundhati Roy', 'India');
INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('The God of Small Things', 1997, '978-0812979657', 399.00, LAST_INSERT_ID());
-- Deliberate 3rd statement constraint failure (duplicate ISBN '978-0451524935'):
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('Duplicate ISBN Book', 2001, '978-0451524935', 299.00, 1);
-- -> ERROR 1062 (23000): Duplicate entry '978-0451524935' for key 'books.isbn'
-- Application error handler detects the failure and issues ROLLBACK so none of the 3 inserts persist:
ROLLBACK;

SELECT id, name FROM authors WHERE name = 'Arundhati Roy';
-- -> Empty set (0.00 sec) — entire 3-step unit rolled back cleanly.
-- Explanation: In MySQL, a single statement error only aborts that statement while leaving the
-- transaction open, so the application must catch the error and execute ROLLBACK to undo the
-- earlier two inserts and preserve all-or-nothing atomicity.

-- Reflection (What transactions change—and do NOT change—about Day 20's fear):
-- Wrapping writes in START TRANSACTION lets you inspect modified rows with SELECT and undo
-- mistakes via ROLLBACK before committing, removing the fear of irreversible errors while a
-- transaction is open. However, once COMMIT executes, the changes become permanent and cannot
-- be undone by ROLLBACK, so verifying with SELECT before COMMIT remains essential.
