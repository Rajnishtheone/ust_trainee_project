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

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1),
    ('The Guide', 1958, '978-0143414988', 1),
    ('1984', 1949, '978-0451524935', 2),
    ('Nexus', 2024, '978-0593734223', 3),
    ('Unstoppable Us', 2022, '978-0593643464', 3);

-- Only 3 of the 5 books receive reviews ('Malgudi Days' has 2 reviews; 'The Guide' and 'Unstoppable Us' have 0)
INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (1, 4),
    (3, 5),
    (4, 4);

-- 1. Two-table INNER JOIN: each book's title alongside its author's name
SELECT
    b.id AS book_id,
    b.title AS book_title,
    a.name AS author_name
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id
ORDER BY b.id ASC;

-- 2. Three-table INNER JOIN: authors -> books -> reviews
SELECT
    a.name AS author_name,
    b.title AS book_title,
    r.id AS review_id,
    r.rating
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id = b.id
ORDER BY r.id ASC;

-- 3. Compare 3-table INNER JOIN row count against COUNT(*) FROM books
SELECT
    (SELECT COUNT(*) FROM books) AS total_books,
    (SELECT COUNT(*)
     FROM authors AS a
     INNER JOIN books AS b ON b.author_id = a.id
     INNER JOIN reviews AS r ON r.book_id = b.id) AS three_table_join_rows;
-- Comparison comment:
-- `books` has 5 rows, whereas the 3-table INNER JOIN returns 4 rows.
-- Two books ('The Guide' and 'Unstoppable Us') have 0 reviews so they are excluded completely,
-- while 'Malgudi Days' has 2 reviews so it appears twice (2 + 1 + 1 = 4 rows).

-- Stretch: Per-book review status without using GROUP BY
SELECT DISTINCT
    b.id AS book_id,
    b.title AS book_title,
    EXISTS (SELECT 1 FROM reviews AS r2 WHERE r2.book_id = b.id) AS has_reviews
FROM books AS b
LEFT JOIN reviews AS r ON r.book_id = b.id
ORDER BY b.id ASC;

-- Reflection (Why 3-table INNER JOIN row count != COUNT(*) FROM books):
-- An INNER JOIN only emits rows when a matching record exists across all joined tables,
-- so books with zero reviews disappear from the output, while a book with multiple reviews
-- produces one output row per review rather than one row per book.
