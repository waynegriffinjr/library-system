"""
Module 3 Project: Library Management System
cli.py — Command-line interface

Your job: Implement each menu handler function below.
The main menu loop is already provided — just fill in the handlers.
"""
from sqlalchemy import create_engine, String, Integer, Boolean, ForeignKey, Table, Column, Date, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session, sessionmaker
from datetime import date, timedelta


from library_system import (
    init_db, add_author, add_book, add_borrower,
    checkout_book, return_book, find_books_by_author,
    get_overdue_books, get_popular_genres, get_available_books, SessionLocal
)

from library_system import Author, Book, Borrower, Checkout, Genre



def menu_add_book():
    """Prompt for book details and add to the database."""
    
    title       = input("Please enter the following: Title: ")
    isbn        = input("ISBN: ")
    author_name = input("Author Name: ")
    year        = input("Punlished Year: ")
    genres      = input("Genre(s) (comma-separated): ").split(",") # Converts genre(s) string into a list.
    
    with SessionLocal() as session: # Checks if the author exists.
        stmt   = select(Author).where(Author.name == author_name)
        author = session.execute(stmt).scalars().first()
        
        if author is None: # Adds new author.
            author = Author(name=author_name)
            session.add(author)
            session.commit()
    
        add_book(title, isbn, author.id , year, genres) # Calls add_book() with author_id and genre list.
        
    print(f"{title} added to the system successfully!")


def menu_add_borrower():
    """Prompt for borrower details and register in the database."""
    
    name  = input("Please enter the following: Your Name: ")
    email = input("Email: ")
    phone = input("Phone Number: ")
    
    
    add_borrower(name, email, phone)
    print(f"New borrower, {name}, added to the system successfully!")


def menu_checkout():
    """Prompt for book ID and borrower ID, then check out the book."""
    
    available = get_available_books()
    for book in available:
        print(f"{book.title} ID:({book.id})")
        
    book_id     = input("Enter book ID: ")
    borrower_id = input("Enter borrower ID: ")
    
    if book_id is None:
        raise ValueError("Book ID not found. Please try again.")
    
    if borrower_id is None:
        raise ValueError("Borrower ID not found. Please try again or add new Borrower.")
    
    checkout_book(book_id, borrower_id, 14)
    
    print(f"Success! Book checked out for 14 days.")


def menu_return():
    """Prompt for checkout ID and return the book."""
   
    with SessionLocal() as session:
        active = (
            session.query(Checkout)
            .join(Checkout.book)
            .join(Checkout.borrower)
            .filter(Checkout.return_date == None)
            .all()
        )

        print("Checked‑Out Books:")
        for c in active:
            print(f"{c.id}: {c.book.title} — {c.borrower.name} (Due {c.due_date})")

    checkout_id = int(input("Enter checkout ID to return: "))
    return_book(checkout_id)


def menu_search_by_author():
    """Prompt for author name and display matching books."""
    
    author_name = input("Enter Author Name to search for titles: ")
    books = find_books_by_author(author_name)
    
    if not books:
        print(f"No books found for author: {author_name}. Please try again or add new author.")
        return
    
    print(f"\n___ Books by {author_name}: ___")
    for book in books:
        print(f"- {book.title} (ISBN: {book.isbn})")


def menu_overdue():
    """Display all overdue checkouts."""
    
    books = get_overdue_books()
    
    print(f"\n___ All overdue books ___:\n")
    for book in books:
        print(f"- {book.title}")


def menu_popular_genres():
    """Display the most popular genres by checkout count."""
    books = get_popular_genres()
    
    print("___ Most Popular Genres ___:\n")
    for name, count in books:
        print(f"{name}: {count} checkouts")



def main():
    init_db()

    while True:
        print("\n=== Library Management System ===")
        print("1. Add a book")
        print("2. Register a borrower")
        print("3. Check out a book")
        print("4. Return a book")
        print("5. Search by author")
        print("6. View overdue books")
        print("7. View popular genres")
        print("8. Quit")

        choice = input("\nChoose an option (1-8): ").strip()
        try:
            if choice == "1":
                menu_add_book()
            elif choice == "2":
                menu_add_borrower()
            elif choice == "3":
                menu_checkout()
            elif choice == "4":
                menu_return()
            elif choice == "5":
                menu_search_by_author()
            elif choice == "6":
                menu_overdue()
            elif choice == "7":
                menu_popular_genres()
            elif choice == "8":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1-8.")
                
        except ValueError as e:
            print(f"Error: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()
