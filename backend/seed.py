from sqlmodel import Session, select

from app.database import create_db_and_tables, engine
from app.models import Book

BOOKS = [
    ("Dune", "Frank Herbert", 1965, "Sci-Fi"),
    ("1984", "George Orwell", 1949, "Dystopian"),
    ("Pride and Prejudice", "Jane Austen", 1813, "Romance"),
    ("To Kill a Mockingbird", "Harper Lee", 1960, "Fiction"),
    ("The Hobbit", "J.R.R. Tolkien", 1937, "Fantasy"),
    ("Fahrenheit 451", "Ray Bradbury", 1953, "Dystopian"),
    ("The Great Gatsby", "F. Scott Fitzgerald", 1925, "Fiction"),
    ("Brave New World", "Aldous Huxley", 1932, "Dystopian"),
    ("The Catcher in the Rye", "J.D. Salinger", 1951, "Fiction"),
    ("Frankenstein", "Mary Shelley", 1818, "Gothic"),
    ("The Handmaid's Tale", "Margaret Atwood", 1985, "Dystopian"),
    ("Jurassic Park", "Michael Crichton", 1990, "Sci-Fi"),
    ("The Alchemist", "Paulo Coelho", 1988, "Fiction"),
    ("Project Hail Mary", "Andy Weir", 2021, "Sci-Fi"),
]


def seed():
    create_db_and_tables()
    with Session(engine) as session:
        if session.exec(select(Book)).first():
            print("Database already has books, skipping seed")
            return
        session.add_all(Book(title=t, author=a, year=y, genre=g) for t, a, y, g in BOOKS)
        session.commit()
        print(f"Seeded {len(BOOKS)} books")


if __name__ == "__main__":
    seed()
