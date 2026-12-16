from api.extensions import db


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    published_year = db.Column(db.Integer, nullable=False)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
    price = db.Column(db.Numeric(8, 2), nullable=False, default=299.00)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=False)

    author = db.relationship("Author", back_populates="books")
    reviews = db.relationship("Review", back_populates="book", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "published_year": self.published_year,
            "isbn": self.isbn,
            "price": float(self.price) if self.price is not None else None,
            "author_id": self.author_id,
        }


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=True)

    book = db.relationship("Book", back_populates="reviews")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "book_id": self.book_id,
            "rating": self.rating,
        }


# ============================================================================
# N+1 Query Proof (tested with SQLALCHEMY_ECHO=True across 3 authors):
#
# 1) Without joinedload (lazy loading inside loop):
#    authors = db.session.execute(select(Author)).scalars().all()
#    for a in authors:
#        print(a.name, len(a.books))
#    -> Total SQL queries executed: 4 (1 query for all authors + 3 separate SELECTs,
#       one per author -> N + 1 = 3 + 1 = 4 queries).
#
# 2) With joinedload(Author.books):
#    stmt = select(Author).options(joinedload(Author.books))
#    authors = db.session.execute(stmt).unique().scalars().all()
#    for a in authors:
#        print(a.name, len(a.books))
#    -> Total SQL queries executed: 1 (a single LEFT OUTER JOIN fetching authors and books together).
#
# Stretch (3-level eager loading: Author -> Book -> Review):
#    stmt = select(Author).options(joinedload(Author.books).joinedload(Book.reviews))
#    authors = db.session.execute(stmt).unique().scalars().all()
#    -> Total SQL queries executed: 1 (chaining LEFT OUTER JOINs across all three tables).
#
# Reflection (Impact of N+1 at 10,000 authors):
# With 10,000 authors, lazy loading inside a loop fires 10,001 separate database round trips
# over the network instead of 1 query. Even at ~1 ms per network round trip, that adds
# >10 seconds of pure network latency plus 10,000 query parses, causing API timeouts.
# ============================================================================
