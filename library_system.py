"""
Module 3 Project: Library Management System
library_system.py — Database models and query functions
"""

from sqlalchemy import create_engine, String, Integer, Boolean, ForeignKey, Table, Column, Date, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from datetime import date, timedelta

engine = create_engine("sqlite:///library-system.db", echo=False)

class Base(DeclarativeBase):
    pass

# Association table for Book <-> Genre (many-to-many).
book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id",  Integer, ForeignKey("books.id"),  primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.id"), primary_key=True),
)


class Author(Base):
    __tablename__ = "authors"

    # Attributes: id (PK), name (required), bio (optional).
    id: Mapped[int]   = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    bio: Mapped[str]  = mapped_column(String(200), nullable=True)
    
    books = relationship("Book", back_populates="author")



class Genre(Base):
    __tablename__ = "genres"
    
    # Attributes: id (PK), name (required, unique).
    id: Mapped[int]   = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    
    # Many-to-many relationship
    books: Mapped[list["Book"]] = relationship("Book", secondary=book_genres, back_populates="genres") 


class Book(Base):
    __tablename__ = "books"

    # Attributes: id (PK), title (required), isbn (unique, required),
    #             published_year (optional), author_id (FK), available (bool, default True).
    id: Mapped[int]             = mapped_column(Integer, primary_key=True)
    title: Mapped[str]          = mapped_column(String(100), nullable=False)
    isbn: Mapped[int]           = mapped_column(Integer, unique=True, nullable=False)
    published_year: Mapped[int] = mapped_column(Integer, nullable=True)
    author_id: Mapped[int]      = mapped_column(ForeignKey("authors.id")) # FK linking book to author.
    available: Mapped[bool]     = mapped_column(default=True)
    
    # Relationships: author (many-to-one), genres (many-to-many via book_genres)
    author: Mapped["Author"]      = relationship(back_populates="books") # Many-to-one: many books, one Author.
    
    genres: Mapped[list["Genre"]] = relationship("Genre", secondary=book_genres, back_populates="books") # Many-to-many via book_genres table.
    
    checkouts = relationship("Checkout", back_populates="book")



class Borrower(Base):
    __tablename__ = "borrowers"
    # Attributes: id (PK), name (required), email (required, unique), phone (optional).
    id: Mapped[int]    = mapped_column(Integer, primary_key=True)
    name: Mapped[str]  = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    phone: Mapped[int] = mapped_column(Integer, nullable=True)
    
    checkouts = relationship("Checkout", back_populates="borrower")

    

class Checkout(Base):
    __tablename__ = "checkouts"
    
    # Attributes: id (PK), book_id (FK), borrower_id (FK),
    #             checkout_date (date), due_date (date), return_date (date, nullable)
    id: Mapped[int]             = mapped_column(Integer, primary_key=True)
    book_id: Mapped[int]        = mapped_column(ForeignKey("books.id"))
    borrower_id: Mapped[int]    = mapped_column(ForeignKey("borrowers.id"))
    checkout_date: Mapped[date] = mapped_column(default=date.today)
    due_date: Mapped[date]      = mapped_column(default=date.today)
    return_date: Mapped[date]   = mapped_column(nullable=True)
    
    # Relationships: book, borrower
    book: Mapped["Book"]         = relationship(back_populates="checkouts")
    borrower: Mapped["Borrower"] = relationship(back_populates="checkouts")
    
    
def init_db():
    """Creates all database tables. Building the bookshelves."""

    Base.metadata.create_all(engine)
    
SessionLocal = sessionmaker(bind=engine)



# ============================================================
# CRUD FUNCTIONS — implement each one
# ============================================================

def add_author(name: str, bio: str = None):
    """Adds a new author. Returns the created Author object."""

    with SessionLocal() as session: # Opens databse session.
        new_author = Author(name=name, bio=bio) # Creates Author object (model instance).
        session.add(new_author)
        session.commit()
        
        print(f"New Author, {new_author}, Added Successfully.")
        
        return new_author.id
        

def add_book(title: str, isbn: str, author_id: int,
             published_year: int = None, genre_names: list = None):
    """
    Adds a new book. Assigns genres by name (creates genre if it doesn't exist yet).
    Returns the created Book object.
    """
    
    with SessionLocal() as session:
        new_book = Book(
            title=title,
            isbn=isbn, 
            author_id=author_id, 
            published_year=published_year
        )
        session.add(new_book)
        
        if not genre_names:
            session.commit()
            session.refresh(new_book)
            print(f"New Book {new_book} Added Successfully (no genres).")
            return new_book
        
        # Checks genres and adds them if the do not exist.
        genres = []
        for name in genre_names:
            genre = session.query(Genre).filter_by(name=name).first()
            if not genre:
                genre = Genre(name=name)
                session.add(genre)
            genres.append(genre)
        
        new_book.genres = genres
        
        
        # Commits the updated genres provided by the user.
        session.commit()
        session.refresh(new_book)
        
        print(f"New Book, {new_book}, Added Successfully.")
        return new_book.id

def add_borrower(name: str, email: str, phone: str = None):
    """Registers a new borrower. Returns the created Borrower object."""
    
    with SessionLocal() as session:
        new_borrower = Borrower(
            name=name,
            email=email,
            phone=phone
        )
        session.add(new_borrower)
        session.commit()
        session.refresh(new_borrower)
        
        return new_borrower.id
    

def checkout_book(book_id: int, borrower_id: int, days: int = 14):
    """
    Checks out a book. Sets book.available = False. due_date = today + days.
    Raises ValueError if the book is not available.
    Returns the created Checkout object.
    
    I open a session, fetch the book by ID, and validate that it exists and is available. If it’s not, I raise a clear ValueError. If it is, I create a Checkout record using the foreign key IDs, update the book’s availability flag, add the checkout to the session, commit the transaction, refresh the object, and return the Checkout object so the caller has the full record.
    """
    
    with SessionLocal() as session:
        
        book = session.get(Book, book_id) # Queries the book.
        if book is None: raise ValueError("Book not found. Please try again.")
        
        if book.available == False: # Checks availability.
            raise ValueError("Book unavailable for checkout. Sorry for the inconvenience.")
        
        # Creates new Checkout object.
        new_checkout = Checkout(
            book_id=book_id,
            borrower_id=borrower_id,
            due_date=date.today() + timedelta(days=days)
        )
        
        book.available = False # Update: changes and removes availability.
        
        session.add(new_checkout)
        session.commit()
        session.refresh(new_checkout)
        
        return new_checkout
        
    """
        I used session.refresh() becuase the ORM object needs to reflect the exact state of the database after it is committed. It ensures fields like autogenerated IDs or updated columns are fully populated (book availability).
    """
        

def return_book(checkout_id: int):
    """
    Return a book. Sets book.available = True, sets return_date = today.
    Returns the updated Checkout object.
    """
    
    with SessionLocal() as session:
     
        checkout = session.get(Checkout, checkout_id) # Finds the checkout row.
        if checkout is None: raise ValueError("This checkout transaction cannot be found. Please try again.")
        
        book = session.get(Book, checkout.book_id) # Finds the book using the checkout ID.
        if book is None: raise ValueError("Book not found. Sorry for the inconvenience.")
        
        checkout.return_date = date.today()  # Update: Sets the return date to the current date.
        book.available = True # Update: Sets book to available.
        
        session.commit()
        session.refresh(checkout) # Updates the object for return.
        
        return checkout

    """
        To return a book, I query the checkout record by ID. From that record, I get the book ID and query the book. I set the checkout’s return date to today and mark the book as available. Then I commit the transaction and return the updated checkout object.
    """
    

# ============================================================
# QUERY FUNCTIONS
# ============================================================

def find_books_by_author(author_name: str) -> list:
    """Return all books whose author name contains author_name (case-insensitive)."""
    
    with SessionLocal() as session:

        books = (
            session.query(Book)
            .join(Book.author)
            .filter(Author.name.ilike(f"%{author_name}%"))
            .all()
    )
    return books
  

def get_overdue_books() -> list:
    """Return all Checkout objects where due_date < today and return_date is None."""
   
    with SessionLocal() as session:

        overdue = (
            select(Checkout)
            .where(
                Checkout.due_date < date.today(),
                Checkout.return_date == None
            )
        )
        all_overdue = session.execute(overdue).scalars().all()
        return all_overdue


def get_popular_genres(limit: int = 3) -> list:
    """Return the top `limit` genres by checkout count."""
    
    with SessionLocal() as session:
        stmt = (
            select(
                Genre.name,
                func.count(Checkout.id).label("checkout_count")
            )
            .join(Genre.books)
            .join(Book.checkouts)
            .group_by(Genre.id)
            .order_by(func.count(Checkout.id).desc())
            .limit(limit)
        )
        
        return session.execute(stmt).all()


def get_available_books() -> list:
    """Return all Book objects where available == True."""
    
    with SessionLocal() as session:
        stmt = (
            select(Book)
            .where(Book.available.is_(True))
        )
        return session.execute(stmt).scalars().all()