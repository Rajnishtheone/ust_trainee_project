from api.extensions import db

# ============================================================================
# ORIGINAL DAY 19 SQL STATEMENT (side-by-side reference):
#
# CREATE TABLE authors (
#     id INT AUTO_INCREMENT PRIMARY KEY,
#     name VARCHAR(100) NOT NULL,
#     country VARCHAR(80) NOT NULL
# );
# ============================================================================


class Author(db.Model):
    __tablename__ = "authors"  # Replaces: CREATE TABLE authors (...)

    id = db.Column(db.Integer, primary_key=True)  # Replaces: id INT AUTO_INCREMENT PRIMARY KEY
    name = db.Column(db.String(100), nullable=False)  # Replaces: name VARCHAR(100) NOT NULL
    country = db.Column(db.String(80), nullable=False)  # Replaces: country VARCHAR(80) NOT NULL

    books = db.relationship("Book", back_populates="author", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
        }


# Stretch (SQLALCHEMY_ECHO=True generated SQL for `select(Author)`):
# SELECT authors.id, authors.name, authors.country
# FROM authors
# Comparison: Identical to hand-written `SELECT id, name, country FROM authors;`,
# except SQLAlchemy qualifies each column with the table name (`authors.col`) to avoid
# ambiguity when queries later expand with JOINs.

# Reflection (What SQL constraints expressed that Column arguments alone did not):
# Column arguments (`primary_key=True`, `nullable=False`, `unique=True`) map directly to
# primary key, NOT NULL, and UNIQUE rules, but SQL `CHECK` constraints (such as range checks
# like `published_year BETWEEN 1450 AND 2100`) are not expressed via simple Column flags.
# In this architecture, domain range validation is enforced in Python before session commit
# (and optionally via `db.CheckConstraint` in `__table_args__`).
