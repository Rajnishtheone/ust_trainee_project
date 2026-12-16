from sqlalchemy import event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from api import create_app
from api.extensions import db
from api.models import Author, Book, Review


def count_queries(fn):
    """Helper to count exact SQL statements executed by SQLAlchemy during `fn()`."""
    queries = []

    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        queries.append(statement)

    event.listen(db.engine, "before_cursor_execute", before_cursor_execute)
    try:
        result = fn()
    finally:
        event.remove(db.engine, "before_cursor_execute", before_cursor_execute)
    return result, len(queries)


def run_session_demo() -> None:
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Seed initial data to demonstrate N+1 vs joinedload (Assignment 2 verification)
        a1 = Author(name="R. K. Narayan", country="India")
        a2 = Author(name="George Orwell", country="United Kingdom")
        a3 = Author(name="Yuval Noah Harari", country="Israel")
        db.session.add_all([a1, a2, a3])
        db.session.flush()

        b1 = Book(title="Malgudi Days", published_year=1943, isbn="978-0143039655", price=250.00, author_id=a1.id)
        b2 = Book(title="1984", published_year=1949, isbn="978-0451524935", price=350.00, author_id=a2.id)
        b3 = Book(title="Nexus", published_year=2024, isbn="978-0593734223", price=699.00, author_id=a3.id)
        db.session.add_all([b1, b2, b3])
        db.session.flush()

        db.session.add(Review(book_id=b1.id, rating=5))
        db.session.commit()

        # Verify N+1 vs joinedload query counts
        def lazy_loop():
            authors = db.session.execute(select(Author)).scalars().all()
            return [(a.name, len(a.books)) for a in authors]

        def eager_loop():
            stmt = select(Author).options(joinedload(Author.books).joinedload(Book.reviews))
            authors = db.session.execute(stmt).unique().scalars().all()
            return [(a.name, len(a.books)) for a in authors]

        _, lazy_count = count_queries(lazy_loop)
        _, eager_count = count_queries(eager_loop)
        print(f"N+1 lazy query count: {lazy_count} | 3-level joinedload query count: {eager_count}")

        # 1. Create a new Author via db.session.add() + commit() and print auto-generated id
        new_author = Author(name="Arundhati Roy", country="India")
        db.session.add(new_author)
        db.session.commit()
        print(f"1. Created Author ID: {new_author.id} ({new_author.name})")

        # 2. Fetch author, mutate attribute directly (no add() needed), commit, and re-query
        fetched_author = db.session.get(Author, new_author.id)
        fetched_author.country = "Republic of India"
        db.session.commit()

        verified_author = db.session.execute(
            select(Author).where(Author.id == new_author.id)
        ).scalar_one()
        print(f"2. Updated Author Country: {verified_author.country}")

        # 3a. Atomic pair (Author + first Book) committed together via flush() + commit()
        atomic_author = Author(name="Vikram Seth", country="India")
        db.session.add(atomic_author)
        db.session.flush()  # Assigns atomic_author.id without committing yet

        atomic_book = Book(
            title="A Suitable Boy",
            published_year=1993,
            isbn="978-0060786526",
            price=799.00,
            author_id=atomic_author.id,
        )
        db.session.add(atomic_book)
        db.session.commit()
        print(f"3a. Atomic COMMIT succeeded: Author={atomic_author.name}, Book={atomic_book.title}")

        # 3b. Same atomic pair rolled back via db.session.rollback() -> NEITHER row exists
        rolled_back_author = Author(name="Ghost Author", country="Nowhere")
        db.session.add(rolled_back_author)
        db.session.flush()

        rolled_back_book = Book(
            title="Ghost Book",
            published_year=2025,
            isbn="978-0000000000",
            price=199.00,
            author_id=rolled_back_author.id,
        )
        db.session.add(rolled_back_book)
        db.session.rollback()

        author_check = db.session.execute(
            select(Author).where(Author.name == "Ghost Author")
        ).scalar_one_or_none()
        book_check = db.session.execute(
            select(Book).where(Book.isbn == "978-0000000000")
        ).scalar_one_or_none()
        print(f"3b. After ROLLBACK -> author={author_check}, book={book_check}")

        # Stretch: Catch IntegrityError on duplicate ISBN, call db.session.rollback(), and recover
        try:
            dup_book = Book(
                title="Duplicate 1984",
                published_year=1949,
                isbn="978-0451524935",  # Already exists!
                price=300.00,
                author_id=a2.id,
            )
            db.session.add(dup_book)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            print("Stretch: Caught duplicate ISBN IntegrityError and rolled back session cleanly.")

        # Session is healthy again for a valid insert after rollback:
        recovered_book = Book(
            title="Animal Farm",
            published_year=1945,
            isbn="978-0451526342",
            price=220.00,
            author_id=a2.id,
        )
        db.session.add(recovered_book)
        db.session.commit()
        print(f"Stretch: Session recovered and inserted '{recovered_book.title}' (ID={recovered_book.id}).")


# Reflection (db.session.add/commit/rollback vs Day 22 raw START TRANSACTION/COMMIT/ROLLBACK):
# The underlying database guarantee is identical: ACID atomicity enforced by the exact same
# MySQL transaction engine. What changes is how changes are staged—SQLAlchemy's Unit of Work
# tracks Python object state changes in memory and flushes all INSERT/UPDATE/DELETE statements
# together inside a single database transaction when `.commit()` is called (or aborts all of
# them together on `.rollback()`).

if __name__ == "__main__":
    run_session_demo()
