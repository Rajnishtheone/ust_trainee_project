from sqlalchemy import func, select

from api import create_app
from api.extensions import db
from api.models import Author, Book


def run_queries() -> None:
    app = create_app()
    with app.app_context():
        # Ensure sample dataset exists if run standalone
        if db.session.execute(select(func.count(Author.id))).scalar_one() == 0:
            a1 = Author(name="R. K. Narayan", country="India")
            a2 = Author(name="George Orwell", country="United Kingdom")
            a3 = Author(name="Yuval Noah Harari", country="Israel")
            db.session.add_all([a1, a2, a3])
            db.session.flush()
            db.session.add_all([
                Book(title="Malgudi Days", published_year=1943, isbn="978-0143039655", price=250.00, author_id=a1.id),
                Book(title="The Guide", published_year=1958, isbn="978-0143414988", price=300.00, author_id=a1.id),
                Book(title="1984", published_year=1949, isbn="978-0451524935", price=350.00, author_id=a2.id),
                Book(title="Nexus", published_year=2024, isbn="978-0593734223", price=699.00, author_id=a3.id),
                Book(title="Unstoppable Us", published_year=2022, isbn="978-0593643464", price=499.00, author_id=a3.id),
            ])
            db.session.commit()

        # --------------------------------------------------------------------
        # Query 1 (WHERE-only):
        # Original SQL (Day 20):
        # SELECT id, title, published_year FROM books WHERE published_year > 2015;
        # --------------------------------------------------------------------
        stmt_where = select(Book).where(Book.published_year > 2015)
        recent_books = db.session.execute(stmt_where).scalars().all()
        print("Q1 (published_year > 2015):", [b.title for b in recent_books])

        # --------------------------------------------------------------------
        # Query 2 (ORDER BY + LIMIT + OFFSET pagination):
        # Original SQL (Day 20):
        # SELECT id, title, published_year FROM books
        # ORDER BY published_year DESC, title ASC
        # LIMIT 2 OFFSET 2;
        # --------------------------------------------------------------------
        stmt_page = (
            select(Book)
            .order_by(Book.published_year.desc(), Book.title.asc())
            .limit(2)
            .offset(2)
        )
        page_two = db.session.execute(stmt_page).scalars().all()
        print("Q2 (Page 2 sorted):", [(b.title, b.published_year) for b in page_two])

        # --------------------------------------------------------------------
        # Query 3 (INNER JOIN across Book and Author):
        # Original SQL (Day 21):
        # SELECT b.title, a.name AS author_name
        # FROM books AS b
        # INNER JOIN authors AS a ON b.author_id = a.id;
        # --------------------------------------------------------------------
        stmt_join = (
            select(Book.title, Author.name.label("author_name"))
            .join(Author, Book.author_id == Author.id)
            .order_by(Book.id.asc())
        )
        joined_rows = db.session.execute(stmt_join).all()
        print("Q3 (JOIN books -> authors):", [(title, author) for title, author in joined_rows])

        # --------------------------------------------------------------------
        # Query 4 (GROUP BY with aggregate COUNT):
        # Original SQL (Day 21):
        # SELECT a.name, COUNT(b.id) AS book_count
        # FROM authors AS a
        # INNER JOIN books AS b ON b.author_id = a.id
        # GROUP BY a.id, a.name;
        # --------------------------------------------------------------------
        stmt_group = (
            select(Author.name, func.count(Book.id).label("book_count"))
            .join(Book, Book.author_id == Author.id)
            .group_by(Author.id, Author.name)
        )
        grouped_rows = db.session.execute(stmt_group).all()
        print("Q4 (GROUP BY author):", [(name, count) for name, count in grouped_rows])

        # --------------------------------------------------------------------
        # Query 5 (WHERE with LIKE pattern matching):
        # Original SQL (Day 20):
        # SELECT id, title FROM books WHERE title LIKE 'T%';
        # --------------------------------------------------------------------
        stmt_like = select(Book).where(Book.title.like("T%"))
        t_books = db.session.execute(stmt_like).scalars().all()
        print("Q5 (LIKE 'T%'):", [b.title for b in t_books])

        # --------------------------------------------------------------------
        # Primary Key lookup via db.session.get() returning None when missing:
        # --------------------------------------------------------------------
        missing_author = db.session.get(Author, 99999)
        print("PK Lookup (id=99999):", missing_author)
        assert missing_author is None

        # --------------------------------------------------------------------
        # Stretch: Full pipeline (WHERE -> JOIN -> GROUP BY -> HAVING -> ORDER BY)
        # Original SQL (Day 21):
        # SELECT a.name, COUNT(b.id) AS book_count
        # FROM authors AS a
        # INNER JOIN books AS b ON b.author_id = a.id
        # WHERE b.published_year > 2000
        # GROUP BY a.id, a.name
        # HAVING COUNT(b.id) >= 2
        # ORDER BY book_count DESC;
        # --------------------------------------------------------------------
        stmt_pipeline = (
            select(Author.name, func.count(Book.id).label("book_count"))
            .join(Book, Book.author_id == Author.id)
            .where(Book.published_year > 2000)
            .group_by(Author.id, Author.name)
            .having(func.count(Book.id) >= 2)
            .order_by(func.count(Book.id).desc())
        )
        pipeline_rows = db.session.execute(stmt_pipeline).all()
        print("Stretch Pipeline:", [(name, count) for name, count in pipeline_rows])


# Reflection (Hardest query to translate & when raw SQL is still preferable):
# The multi-table `GROUP BY` + `HAVING` + `ORDER BY` aggregate pipeline was the hardest to
# translate because aggregate expressions like `func.count(Book.id)` must be repeated or
# labeled carefully across `select()`, `having()`, and `order_by()`, and multi-column tuples
# bypass `.scalars()`. When writing complex reporting queries with window functions, CTEs,
# or multi-level correlated subqueries, raw SQL (via `sqlalchemy.text()`) is often clearer and
# easier to tune than deeply nested ORM chains.

if __name__ == "__main__":
    run_queries()
