class Book:
    """Represent a book and give a few useful readings for its data."""

    def __init__(self, title: str, author: str, pages: int) -> None:
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        """Return a short description of the book."""
        return f"{self.title} by {self.author}, {self.pages} pages"

    def page_time(self, wpm: int = 250) -> float:
        """Estimate reading time in hours, assuming 300 words per page."""
        words = self.pages * 300
        return words / wpm / 60


fluent = Book("Fluent Python", "Ramalho", 792)
clean_code = Book("Clean Code", "Robert C. Martin", 464)
deep_work = Book("Deep Work", "Cal Newport", 304)

print("Three book dictionaries:")
for book in (fluent, clean_code, deep_work):
    print(book.__dict__)

fluent.pages = 800
print("Instance independence:")
print("Fluent Python pages:", fluent.pages)
print("Clean Code pages:", clean_code.pages)
print("Deep Work pages:", deep_work.pages)

print("Dot call:", fluent.describe())
print("Explicit call:", Book.describe(fluent))
# Both call forms use the same self instance and produce identical output.


class BrokenMissingSelf:
    """Deliberately show what happens when a method forgets self."""

    def broken_method() -> str:
        """This method signature incorrectly has no instance parameter."""
        return "this call will fail"


broken = BrokenMissingSelf()
try:
    broken.broken_method()
except TypeError as error:
    print("Missing-self TypeError:", error)

# Full TypeError message:
# TypeError: BrokenMissingSelf.broken_method() takes 0 positional arguments but 1 was given
# Python passes the object as the first positional argument even for broken_method().
# The broken version miscounted arguments because its function accepted zero parameters,
# while Python supplied one instance.


class FixedMissingSelf:
    """Show the corrected method signature."""

    def fixed_method(self) -> str:
        """Return a successful result after accepting self."""
        return "fixed"


print("Fixed method:", FixedMissingSelf().fixed_method())
print("Fluent Python reading time:", fluent.page_time())


# REFLECTION
# A class can validate and normalize state in __init__, offer methods that operate on
# that state, and expose a self-contained behavioral interface. A plain dict only stores
# fields; it does not define those guarantees or provide Book.describe/page_time behavior.
