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

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1),
    ('The Guide', 1958, '978-0143414988', 1),
    ('1984', 1949, '978-0451524935', 2),
    ('Animal Farm', 1949, '978-0451526342', 2),
    ('Nexus', 2024, '978-0593734223', 3),
    ('Unstoppable Us', 2022, '978-0593643464', 3);

-- 1. Multi-column sort: published_year DESC, then title ASC as tiebreaker
SELECT id, title, published_year
FROM books
ORDER BY published_year DESC, title ASC;

-- 2. Pagination with per_page = 2 ordered by id (OFFSET = (page - 1) * per_page)
-- Page 1, per_page = 2 -> OFFSET = (1 - 1) * 2 = 0
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 0;

-- Page 2, per_page = 2 -> OFFSET = (2 - 1) * 2 = 2
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 2;

-- Page 3, per_page = 2 -> OFFSET = (3 - 1) * 2 = 4
SELECT id, title, published_year FROM books ORDER BY id ASC LIMIT 2 OFFSET 4;

-- 3. Combined filtering, sorting, and pagination (published_year > 2015, page 1 of 3 per page)
SELECT id, title, published_year
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC, id ASC
LIMIT 3 OFFSET 0;

-- Stretch: Deterministic pagination when two books share the same published_year (1949)
SELECT id, title, published_year
FROM books
ORDER BY published_year DESC, id ASC
LIMIT 2 OFFSET 2;
-- Explanation: Without a unique tiebreaker like `id ASC`, MySQL does not guarantee a fixed
-- order for rows with identical `published_year` values across separate queries, which can
-- cause a row to appear twice or be skipped between page 1 and page 2.

-- Reflection (Equivalent OFFSET expression in words):
-- `OFFSET` equals "(page number minus one) multiplied by items per page"—the exact count
-- of rows on earlier pages to skip. For page = 3 and per_page = 4: (3 - 1) * 4 = 8,
-- giving `LIMIT 4 OFFSET 8`, which matches Python's `TRAINEES[8:12]` slice identically.
