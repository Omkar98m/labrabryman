# Library Management System

## Overview
A comprehensive web-based Library Management System built with Flask and SQLite. The system provides complete functionality for managing books, members, and book transactions with automated fine calculation and detailed reporting capabilities.

## Recent Changes
- **October 29, 2025**: Initial implementation completed
  - Created Flask application with SQLite database
  - Implemented all CRUD operations for books and members
  - Added book issue/return system with fine calculation
  - Created comprehensive reporting system
  - Fixed critical data integrity issues (foreign key enforcement, deletion safeguards)

## Project Architecture

### Technology Stack
- **Backend**: Python 3.11 with Flask framework
- **Database**: SQLite (embedded, auto-initializing)
- **Frontend**: HTML5, CSS3, JavaScript with Bootstrap 5
- **Icons**: Bootstrap Icons

### Database Schema
1. **books table**: Stores book information (title, author, ISBN, category, copies, publication year)
2. **members table**: Stores member information (name, email, phone, membership date, status)
3. **transactions table**: Tracks book issues and returns with foreign keys to books and members

### Key Features
- **Dashboard**: Real-time statistics and recent transaction history
- **Book Management**: Full CRUD with search/filter by title, author, ISBN, category
- **Member Management**: Registration, edit, delete with transaction history validation
- **Issue Books**: 3-book limit per member, 15-day automatic due date calculation
- **Return Books**: Automatic fine calculation (₹10/day for overdue books)
- **Reports**: Top borrowed books, active members, overdue books, category distribution, total fines
- **Transaction History**: Filterable by status and date range

### Business Rules
- Members can borrow maximum 3 books at a time
- Books are issued for 15 days
- Overdue fine: ₹10 per day
- Books/members with transaction history cannot be deleted
- Foreign key constraints enforced for data integrity

### File Structure
```
.
├── app.py                 # Main Flask application
├── library.db            # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html        # Base layout with navigation
│   ├── index.html       # Dashboard
│   ├── books.html       # Book listing
│   ├── add_book.html    # Add book form
│   ├── edit_book.html   # Edit book form
│   ├── members.html     # Member listing
│   ├── add_member.html  # Member registration
│   ├── edit_member.html # Edit member form
│   ├── issue_book.html  # Issue book interface
│   ├── return_book.html # Return book interface
│   ├── reports.html     # Reports and analytics
│   └── transactions.html # Transaction history
└── replit.md            # Project documentation
```

## User Preferences
- Clean, responsive design with Bootstrap
- Form validation on both client and server side
- Confirmation dialogs for destructive operations
- Clear success/error messaging with alerts
- Search and filter capabilities on all listing pages

## Development Notes
- Foreign key constraints are enforced via `PRAGMA foreign_keys=ON`
- All SQL queries use parameterized statements to prevent SQL injection
- Session secret is loaded from environment variable `SESSION_SECRET`
- Debug mode is ON for development (disable for production)
- Sample data is automatically inserted on first run

## Future Enhancements
- User authentication system (librarian vs member roles)
- Email notifications for due date reminders
- Book reservation system
- Advanced reporting with charts and graphs
- Barcode/QR code support for books and member cards
