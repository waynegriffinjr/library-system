"""
seed_data.py — Populate the database with sample data for testing.
Run this AFTER implementing the models in library_system.py:
    python seed_data.py
"""

from library_system import checkout_book, init_db, add_author, add_book, add_borrower

def seed():
    init_db()
    print("Database initialized.")

    # Add sample authors.
    tolkien_id = add_author("J.R.R. Tolkien", "Author of The Lord of the Rings")
    austen_id  = add_author("Jane Austen")
    huyen_id   = add_author("Chip Huyen")
    
    # Add sample books.
    hobbit_id = add_book("The Hobbit", "978-0618260300", tolkien_id, 1937, ["Fantasy", "Adventure"])
    pride_id = add_book("Pride and Prejudice", "978-0141439518", austen_id, 1813, ["Fiction", "Romance"])
    rings_id = add_book("The Lord of the Rings: Fellowship of the Ring", "978-0618260301", tolkien_id, 1954, ["Fantasy", "Adventure"])
    sense_id = add_book("Sense and Sensibility", "978-0141439519", austen_id, 1811, ["Fiction", "Romance"])
    king_id = add_book("The Lord of the Rings: Return of the King", "978-0618260303", tolkien_id, 1955, ["Fantasy", "Adventure"])
    ai_id = add_book("AI Engineering", "978-0618260333", huyen_id, 2025, ["Technology, Non-Fiction"])
    
    # Add sample borrowers.
    alice_id = add_borrower("Alice Chen", "alice@example.com", "555-0101")
    bob_id   = add_borrower("Bob Martinez", "bob@example.com")
    will_id  = add_borrower("William Stone", "will@example.com", "555-0102")
    chad_id  = add_borrower("Chad Jackson", "chad@example.com")
    
    # Add sample checkouts.
    checkout_book(hobbit_id, alice_id, 14)
    checkout_book(pride_id, bob_id, 14)
    checkout_book(rings_id, alice_id, 14)
    checkout_book(king_id, will_id, 14)
    checkout_book(sense_id, alice_id, 14)
    checkout_book(ai_id, chad_id, 14)


    print("Seed complete!")

if __name__ == "__main__":
    seed()
