USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(80) NOT NULL
);

-- ON DELETE choice: RESTRICT
-- Justification: Books in a library catalog should not vanish automatically if an author
-- row is deleted by mistake; deleting an author with active books should be blocked so
-- books are explicitly reassigned or archived first.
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
    ('George Orwell', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1),
    ('1984', 1949, '978-0451524935', 2);

-- Deliberate foreign key violations tested in MySQL Workbench:
-- 1. Insert book with non-existent author_id (999):
--    INSERT INTO books (title, published_year, isbn, author_id) VALUES ('Ghost Book', 2020, '978-9999999999', 999);
--    -> ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)
--
-- 2. Delete author who still has books (id = 1):
--    DELETE FROM authors WHERE id = 1;
--    -> ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- Confirming via SELECT that both author 1 and their book survived untouched:
SELECT * FROM authors;
SELECT * FROM books;

-- Stretch: Self-referencing FOREIGN KEY (mentors.mentor_id -> mentors.id)
DROP TABLE IF EXISTS mentors;

CREATE TABLE mentors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mentor_id INT DEFAULT NULL,
    CONSTRAINT fk_mentor_self
        FOREIGN KEY (mentor_id) REFERENCES mentors(id)
        ON DELETE SET NULL
);

INSERT INTO mentors (id, name, mentor_id) VALUES
    (1, 'Priya', NULL),
    (2, 'Rahul', 1),
    (3, 'Ananya', 2);

SELECT m.id, m.name AS mentee, p.name AS reports_to
FROM mentors m
LEFT JOIN mentors p ON m.mentor_id = p.id;

-- Reflection (author -> books vs trainee -> submissions ON DELETE choice):
-- No, I would NOT make the same choice. For `author -> books`, `ON DELETE RESTRICT` is
-- right because a book remains a standalone catalog item even if an author record is
-- removed. For `trainee -> submissions`, `ON DELETE CASCADE` is right because an
-- assignment submission has no independent meaning once the trainee is deleted from the
-- programme, so orphaned submissions should be cleaned up automatically.
