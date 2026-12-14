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

-- Includes one row with rating = NULL to contrast COUNT(*) vs COUNT(rating)
INSERT INTO reviews (book_id, rating) VALUES
    (1, 5),
    (1, 4),
    (3, 5),
    (4, 5),
    (4, NULL);

-- ============================================================================
-- TASK 1: Aggregates Over the Whole Table
-- ============================================================================

-- 1a. Total book count, earliest year, and latest published_year
SELECT
    COUNT(*) AS total_books,
    MIN(published_year) AS earliest_year,
    MAX(published_year) AS latest_year
FROM books;

-- 1b. Average rating across all reviews and COUNT(*) vs COUNT(rating) comparison
SELECT
    COUNT(*) AS total_review_rows,
    COUNT(rating) AS non_null_ratings,
    ROUND(AVG(rating), 2) AS avg_rating
FROM reviews;
-- Explanation:
-- `COUNT(*)` returns 5 because there are 5 rows in `reviews`, whereas `COUNT(rating)` returns 4
-- because one review row has `rating = NULL`, and `COUNT(column)` ignores NULL values.

-- ============================================================================
-- TASK 2: GROUP BY and HAVING Together
-- ============================================================================

-- 1. Per-author summary: book_count and avg_published_year
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    ROUND(AVG(b.published_year), 1) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.id ASC;

-- 2. Deliberate WHERE-with-aggregate error (commented out so script runs cleanly):
-- SELECT a.name AS author_name, COUNT(b.id) AS book_count
-- FROM authors AS a
-- INNER JOIN books AS b ON b.author_id = a.id
-- WHERE COUNT(b.id) > 1
-- GROUP BY a.id, a.name;
-- -> ERROR 1111 (HY000): Invalid use of group function

-- Fixed with HAVING: only authors with MORE THAN ONE book
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1
ORDER BY book_count DESC;

-- 3. Combined pipeline: WHERE -> GROUP BY -> HAVING -> ORDER BY
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;

-- Stretch: HAVING filtering on a DIFFERENT aggregate (AVG(r.rating)) than SELECT (COUNT)
SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(DISTINCT b.id) AS reviewed_book_count
FROM authors AS a
INNER JOIN books AS b ON b.author_id = a.id
INNER JOIN reviews AS r ON r.book_id = b.id
GROUP BY a.id, a.name
HAVING AVG(r.rating) > 4
ORDER BY reviewed_book_count DESC;

-- Reflection (Execution order of WHERE, GROUP BY, HAVING, and ORDER BY in Task 2.3):
-- 1. WHERE filtered individual book rows first so only books published after 2000 entered the pipeline.
-- 2. GROUP BY bucketed those surviving post-2000 book rows by author (`a.id, a.name`).
-- 3. HAVING filtered out any author group whose aggregated `COUNT(b.id)` was fewer than 2 books.
-- 4. ORDER BY sorted the final qualifying author groups in descending order of `book_count`.
