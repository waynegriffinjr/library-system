# Library Management System

A Python + SQLAlchemy project that models a real-world library backend with full CRUD operations, relational database design, and a menu-driven command-line interface. This system manages authors, books, borrowers, checkouts, returns, overdue tracking, and genre analytics.

## Overview
The Library Management System demonstrates core backend engineering concepts: ORM modeling, many-to-many and one-to-many relationships, database querying, error handling, and CLI-driven workflows. It was built as part of Coding Temple’s Module 3 curriculum to showcase practical database skills and Python application structure.

## Features
- Add and manage authors  
- Add books with genres, ISBNs, and publication details  
- Register borrowers with contact information  
- Check out books (sets availability and due dates)  
- Return books (sets return date and restores availability)  
- Search books by author (case-insensitive)  
- View overdue books  
- View most popular genres by checkout count  
- Seed script for preloading authors, books, borrowers, and checkouts  

## Project Structure
library-system/
│
├── library_system.py      # Models, CRUD functions, and queries
├── cli.py                 # Interactive command-line interface
├── seed_data.py           # Database seeding script
├── library-system.db      # SQLite database (auto-generated)
└── README.md              # Project documentation


## Technologies Used
- Python 3.14  
- SQLAlchemy ORM  
- SQLite  
- Datetime / Timedelta  
- Command-Line Interface (CLI)

## Running the Application
### 1. Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate

### 2. Install Dependencies
pip install sqlalchemy

### 3. Add data / Launch CLI


## Learning Objectives Demonstrated
- Relational database modeling
- Many-to-many and one-to-many relationships
- ORM querying and filtering
- CRUD operations
- CLI application design
- Error handling and user-friendly messaging

## Author
Created by Wayne Griffin  
Blanchester, OH
