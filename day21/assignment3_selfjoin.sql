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

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom'),
    ('Yuval Noah Harari', 'Israel'),
    ('Arundhati Roy', 'India');

-- 1. Add self-referencing foreign key `mentor_id` to `authors`
ALTER TABLE authors ADD COLUMN mentor_id INT NULL;
ALTER TABLE authors
    ADD CONSTRAINT fk_authors_mentor
    FOREIGN KEY (mentor_id) REFERENCES authors(id)
    ON DELETE SET NULL;

-- 2. Assign mentor relationships (creating a two-level chain: Harari -> Orwell -> R. K. Narayan)
UPDATE authors SET mentor_id = 1 WHERE id IN (2, 4); -- Orwell and Arundhati Roy mentored by R. K. Narayan
UPDATE authors SET mentor_id = 2 WHERE id = 3;        -- Harari mentored by Orwell

-- 3. Deliberate self-join WITHOUT aliases (commented out so script runs cleanly):
-- SELECT name, name FROM authors LEFT JOIN authors ON mentor_id = id;
-- -> ERROR 1066 (42000): Not unique table/alias: 'authors'

-- Self-join WITH two clearly named aliases (`author` and `mentor`)
SELECT
    author.id AS author_id,
    author.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS author
LEFT JOIN authors AS mentor ON author.mentor_id = mentor.id
ORDER BY author.id ASC;

-- Stretch: Two-level self-join returning (author, mentor, mentor's mentor) in one row
SELECT
    author.name AS author_name,
    mentor.name AS mentor_name,
    grand_mentor.name AS mentors_mentor_name
FROM authors AS author
LEFT JOIN authors AS mentor ON author.mentor_id = mentor.id
LEFT JOIN authors AS grand_mentor ON mentor.mentor_id = grand_mentor.id
ORDER BY author.id ASC;

-- Reflection (Why self-join must use LEFT JOIN when mentor_id is nullable):
-- Root authors (such as R. K. Narayan) have `mentor_id = NULL` because they have no mentor above
-- them; an INNER JOIN would silently drop every top-level author from the result, whereas a
-- LEFT JOIN keeps all authors and displays NULL when no mentor exists.
