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
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT DEFAULT NULL,
    CONSTRAINT fk_reviews_book
        FOREIGN KEY (book_id) REFERENCES books(id)
        ON DELETE CASCADE
);

-- Author 4 ('Arundhati Roy') has 0 books to test the 3-table LEFT JOIN stretch
INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel'),
    ('Arundhati Roy', 'India');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1),
    ('The Guide', 1958, '978-0143414988', 1),
    ('1984', 1949, '978-0451524935', 2),
    ('Nexus', 2024, '978-0593734223', 3),
    ('Unstoppable Us', 2022, '978-0593643464', 3);

INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (1, 4),
    (3, 5),
    (4, 4);

-- 1. LEFT JOIN books -> reviews so every book appears, reviewed or not
SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.id AS review_id,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
ORDER BY b.id ASC, r.id ASC;
-- Row count explanation:
-- This LEFT JOIN returns 6 rows compared to 4 rows in Assignment 1's INNER JOIN because
-- the 2 unreviewed books ('The Guide' and 'Unstoppable Us') are preserved with NULL review columns
-- instead of being dropped.

-- 2. LEFT JOIN + IS NULL: list ONLY books with zero reviews
SELECT
    b.id AS book_id,
    b.title AS book_title,
    b.published_year
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
WHERE r.id IS NULL
ORDER BY b.id ASC;

-- 3a. RIGHT JOIN version (keeps every book from the right table)
SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating
FROM reviews AS r
RIGHT JOIN books AS b ON r.book_id = b.id
ORDER BY b.id ASC, r.id ASC;

-- 3b. Equivalent LEFT JOIN version with table order swapped (produces identical 6 rows)
SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
ORDER BY b.id ASC, r.id ASC;

-- Stretch: 3-table LEFT JOIN (authors -> books -> reviews) preserving every author
SELECT
    a.id AS author_id,
    a.name AS author_name,
    b.title AS book_title,
    r.rating
FROM authors AS a
LEFT JOIN books AS b ON b.author_id = a.id
LEFT JOIN reviews AS r ON r.book_id = b.id
ORDER BY a.id ASC, b.id ASC, r.id ASC;
-- Returns 'Arundhati Roy' with NULL book_title and NULL rating, plus unreviewed books with NULL rating.

-- Reflection (Question INNER JOIN cannot answer):
-- INNER JOIN cannot answer "Which books in our catalog have zero reviews yet?" because it
-- discards unmatched rows; LEFT JOIN combined with `WHERE r.id IS NULL` answered that exact
-- question by preserving unreviewed books with NULL right-side columns and filtering for them.
