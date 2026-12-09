class BankAccount:
    """Represent a simple bank account with a shared class interest rate."""

    interest_rate = 0.03
    total_accounts = 0

    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.balance = balance
        BankAccount.total_accounts += 1


alice_account = BankAccount("Alice", 1_000.0)
bob_account = BankAccount("Bob", 1_500.0)

BankAccount.interest_rate = 0.04
print("Class rate changed:")
print("Alice:", alice_account.interest_rate)
print("Bob:", bob_account.interest_rate)

alice_account.interest_rate = 0.05
print("One instance shadowed:")
print("Alice:", alice_account.interest_rate)
print("Bob:", bob_account.interest_rate)
print("Alice shadow in __dict__:", alice_account.__dict__)
# Attribute lookup checks the instance dictionary first and the class second.
# Assignment through alice_account writes only an instance attribute.
print("Total accounts:", BankAccount.total_accounts)


class BuggyPlaylist:
    """Demonstrate the mutable class-attribute trap."""

    songs: list[str] = []


buggy_one = BuggyPlaylist()
buggy_two = BuggyPlaylist()
buggy_one.songs.append("Song A")
print("Buggy shared songs:", buggy_two.songs)
# Both objects share BuggyPlaylist.songs, so appending through one leaks into the other.


class Playlist:
    """Keep a separate song list for every playlist instance."""

    def __init__(self) -> None:
        self.songs: list[str] = []


playlist_one = Playlist()
playlist_two = Playlist()
playlist_one.songs.append("Song A")
print("Fixed playlist one:", playlist_one.songs)
print("Fixed playlist two:", playlist_two.songs)

# This is the same underlying rule as Day 8 mutable defaults: a mutable object created
# in a shared/class/default location is reused, while creating it inside __init__ gives
# each call a fresh object.


# REFLECTION
# Assignment (obj.attr = value) writes a new value into the instance namespace or replaces
# an instance field, leaving the class object unchanged. A method call such as
# obj.attr_list.append(x) mutates the list object itself rather than reassigning attr;
# if that list is shared through class lookup, every object sees the mutation.
