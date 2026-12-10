-- ============================================================================
-- PART 1: Evolving a Live Schema (ALTER TABLE) & Adding Indexes
-- ============================================================================
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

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
    temp_notes VARCHAR(50) DEFAULT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('R. K. Narayan', 'India'),
    ('George Orwell', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id, temp_notes) VALUES
    ('Malgudi Days', 1943, '978-0143039655', 1, 'Classic'),
    ('1984', 1949, '978-0451524935', 2, 'Dystopian');

-- 1a. ADD a new column to a populated table
ALTER TABLE books ADD COLUMN publisher VARCHAR(100) DEFAULT 'Unknown';
DESCRIBE books;

-- 1b. MODIFY an existing column's length
ALTER TABLE books MODIFY COLUMN title VARCHAR(250) NOT NULL;
DESCRIBE books;

-- 1c. DROP the practice column and confirm existing rows survived
ALTER TABLE books DROP COLUMN temp_notes;
DESCRIBE books;
SELECT * FROM books;

-- 2. CREATE two indexes with justifications:
-- Index 1 (Foreign Key): speeds up JOINs and queries fetching all books by a specific author.
CREATE INDEX idx_books_author_id ON books(author_id);

-- Index 2 (Frequently Filtered Column): speeds up filtering and range queries by publication year.
CREATE INDEX idx_books_published_year ON books(published_year);


-- ============================================================================
-- PART 2: Gym Management System Schema
-- ============================================================================
CREATE DATABASE IF NOT EXISTS gym_management;
USE gym_management;

DROP TABLE IF EXISTS class_bookings;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS members;

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    joined_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    specialty VARCHAR(80) NOT NULL,
    hourly_rate DECIMAL(8,2) NOT NULL CHECK (hourly_rate > 0)
);

CREATE TABLE class_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    scheduled_at DATETIME NOT NULL,
    booking_status VARCHAR(20) NOT NULL DEFAULT 'confirmed',
    CONSTRAINT fk_booking_member
        FOREIGN KEY (member_id) REFERENCES members(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_booking_trainer
        FOREIGN KEY (trainer_id) REFERENCES trainers(id)
        ON DELETE RESTRICT,
    -- Stretch: composite UNIQUE across two columns (member_id, scheduled_at)
    CONSTRAINT uq_member_slot UNIQUE (member_id, scheduled_at)
);

CREATE INDEX idx_bookings_trainer_id ON class_bookings(trainer_id);
CREATE INDEX idx_bookings_scheduled_at ON class_bookings(scheduled_at);

INSERT INTO members (full_name, email, phone) VALUES
    ('Aarav Sharma', 'aarav@example.com', '9876543210'),
    ('Meera Nair', 'meera@example.com', '9876543211');

INSERT INTO trainers (full_name, specialty, hourly_rate) VALUES
    ('Vikram Rao', 'Strength & Conditioning', 1200.00),
    ('Sneha Menon', 'Yoga & Mobility', 950.00);

INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at) VALUES
    (1, 1, 'HIIT Strength', '2026-12-12 07:00:00'),
    (1, 2, 'Morning Vinyasa', '2026-12-12 08:30:00'),
    (2, 1, 'HIIT Strength', '2026-12-12 07:00:00');

-- Stretch proof (duplicate (member_id, scheduled_at) pair rejected while individual columns repeat):
-- INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at) VALUES (1, 2, 'Clash Class', '2026-12-12 07:00:00');
-- -> ERROR 1062 (23000): Duplicate entry '1-2026-12-12 07:00:00' for key 'class_bookings.uq_member_slot'

SELECT * FROM class_bookings;

-- Design Note (Primary Key Strategy & Riskiest ON DELETE Decision):
-- Every table uses a surrogate `INT AUTO_INCREMENT PRIMARY KEY` so row identifiers stay
-- compact, immutable, and independent of changeable personal details like email or phone.
-- The riskiest ON DELETE decision was `trainers -> class_bookings`: using CASCADE would
-- silently wipe out scheduled member sessions if a trainer record were deleted, so
-- `ON DELETE RESTRICT` was chosen to force reassigning or cancelling classes first.

-- Reflection (Comparing Gym Schema Design to the Trainee Schema):
-- Like the Trainee schema (batches -> trainees -> submissions), the gym schema separates
-- independent entities (`members` and `trainers`) from the transaction/event table
-- (`class_bookings`). The hardest ON DELETE decision was `trainers -> class_bookings`,
-- which required asking: "If a trainer leaves the gym, should upcoming member bookings
-- vanish silently or alert staff to reassign the class?" Asking that real-world question
-- made `ON DELETE RESTRICT` the clear choice.
