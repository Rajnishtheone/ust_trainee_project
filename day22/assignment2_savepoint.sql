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

-- ============================================================================
-- 1-3. Insert 3 books with SAVEPOINTs, recover from 3rd failure, retry, COMMIT
-- ============================================================================
START TRANSACTION;

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Malgudi Days', 1943, '978-0143039655', 250.00, 1);
SAVEPOINT sp_after_book1;

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('The Guide', 1958, '978-0143414988', 300.00, 1);
SAVEPOINT sp_after_book2;

-- Deliberate 3rd insert failure (duplicate ISBN '978-0143039655' from book 1):
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('1984', 1949, '978-0143039655', 350.00, 2);
-- -> ERROR 1062 (23000): Duplicate entry '978-0143039655' for key 'books.isbn'

-- Recover back to sp_after_book2 without losing 'Malgudi Days' or 'The Guide':
ROLLBACK TO SAVEPOINT sp_after_book2;

-- Retry corrected 3rd insert with valid unique ISBN:
INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('1984', 1949, '978-0451524935', 350.00, 2);

COMMIT;

-- Confirm all 3 books are saved:
SELECT id, title, published_year, isbn, price, author_id FROM books ORDER BY id ASC;

-- ============================================================================
-- Stretch: Two layered savepoints, rolling back to the FIRST savepoint
-- ============================================================================
START TRANSACTION;

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Animal Farm', 1945, '978-0451526342', 220.00, 2);
SAVEPOINT sp_layer1;

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('Swami and Friends', 1935, '978-0143039648', 240.00, 1);
SAVEPOINT sp_layer2;

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('The Bachelor of Arts', 1937, '978-0143039662', 260.00, 1);

-- Roll back past sp_layer2 all the way to sp_layer1:
ROLLBACK TO SAVEPOINT sp_layer1;

COMMIT;

-- 'Animal Farm' survives; 'Swami and Friends' and 'The Bachelor of Arts' were discarded:
SELECT id, title, isbn FROM books ORDER BY id ASC;

-- Reflection (ROLLBACK TO SAVEPOINT vs full ROLLBACK):
-- Calling `ROLLBACK TO SAVEPOINT` only undoes statements executed after that named checkpoint
-- while keeping all earlier work staged and leaving the transaction open for further queries.
-- By contrast, plain `ROLLBACK` discards every change made since `START TRANSACTION` and
-- terminates the transaction completely.
