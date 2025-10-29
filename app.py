from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

DATABASE = 'library.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE,
            category TEXT,
            total_copies INTEGER,
            available_copies INTEGER,
            publication_year INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            membership_date DATE,
            status TEXT DEFAULT 'Active'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            member_id INTEGER,
            issue_date DATE,
            due_date DATE,
            return_date DATE,
            fine_amount DECIMAL DEFAULT 0,
            status TEXT DEFAULT 'Issued',
            FOREIGN KEY (book_id) REFERENCES books(book_id),
            FOREIGN KEY (member_id) REFERENCES members(member_id)
        )
    ''')
    
    cursor.execute('SELECT COUNT(*) as count FROM books')
    if cursor.fetchone()['count'] == 0:
        sample_books = [
            ('To Kill a Mockingbird', 'Harper Lee', '978-0-06-112008-4', 'Fiction', 3, 3, 1960),
            ('1984', 'George Orwell', '978-0-452-28423-4', 'Fiction', 2, 2, 1949),
            ('Pride and Prejudice', 'Jane Austen', '978-0-14-143951-8', 'Romance', 2, 2, 1813),
            ('The Great Gatsby', 'F. Scott Fitzgerald', '978-0-7432-7356-5', 'Fiction', 4, 4, 1925),
            ('Moby Dick', 'Herman Melville', '978-0-14-243724-7', 'Adventure', 2, 2, 1851),
            ('War and Peace', 'Leo Tolstoy', '978-0-14-303999-0', 'Historical', 1, 1, 1869),
            ('The Catcher in the Rye', 'J.D. Salinger', '978-0-316-76948-0', 'Fiction', 3, 3, 1951),
            ('The Hobbit', 'J.R.R. Tolkien', '978-0-547-92822-7', 'Fantasy', 5, 5, 1937),
            ('Harry Potter and the Philosopher\'s Stone', 'J.K. Rowling', '978-0-439-70818-8', 'Fantasy', 6, 6, 1997),
            ('The Lord of the Rings', 'J.R.R. Tolkien', '978-0-544-00341-5', 'Fantasy', 3, 3, 1954),
            ('Introduction to Algorithms', 'Thomas H. Cormen', '978-0-262-03384-8', 'Computer Science', 2, 2, 2009),
            ('Clean Code', 'Robert C. Martin', '978-0-132-35088-4', 'Computer Science', 3, 3, 2008),
        ]
        cursor.executemany('''
            INSERT INTO books (title, author, isbn, category, total_copies, available_copies, publication_year)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_books)
        
        sample_members = [
            ('John Doe', 'john.doe@email.com', '9876543210', '2024-01-15', 'Active'),
            ('Jane Smith', 'jane.smith@email.com', '9876543211', '2024-02-20', 'Active'),
            ('Alice Johnson', 'alice.j@email.com', '9876543212', '2024-03-10', 'Active'),
            ('Bob Williams', 'bob.w@email.com', '9876543213', '2024-04-05', 'Active'),
            ('Charlie Brown', 'charlie.b@email.com', '9876543214', '2024-05-12', 'Active'),
        ]
        cursor.executemany('''
            INSERT INTO members (name, email, phone, membership_date, status)
            VALUES (?, ?, ?, ?, ?)
        ''', sample_members)
        
        sample_transactions = [
            (1, 1, '2024-10-01', '2024-10-16', None, 0, 'Issued'),
            (2, 2, '2024-10-05', '2024-10-20', None, 0, 'Issued'),
            (9, 3, '2024-09-15', '2024-09-30', '2024-10-02', 20, 'Returned'),
        ]
        cursor.executemany('''
            INSERT INTO transactions (book_id, member_id, issue_date, due_date, return_date, fine_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_transactions)
        
        cursor.execute('UPDATE books SET available_copies = available_copies - 1 WHERE book_id = 1')
        cursor.execute('UPDATE books SET available_copies = available_copies - 1 WHERE book_id = 2')
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as total FROM books')
        total_books = cursor.fetchone()['total']
        
        cursor.execute('SELECT SUM(available_copies) as available FROM books')
        available_books = cursor.fetchone()['available'] or 0
        
        cursor.execute('SELECT COUNT(*) as total FROM members WHERE status = "Active"')
        total_members = cursor.fetchone()['total']
        
        cursor.execute('SELECT COUNT(*) as total FROM transactions WHERE status = "Issued"')
        active_transactions = cursor.fetchone()['total']
        
        cursor.execute('''
            SELECT t.*, b.title, m.name 
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            ORDER BY t.transaction_id DESC
            LIMIT 5
        ''')
        recent_transactions = cursor.fetchall()
        
        conn.close()
        
        return render_template('index.html',
                             total_books=total_books,
                             available_books=available_books,
                             total_members=total_members,
                             active_transactions=active_transactions,
                             recent_transactions=recent_transactions)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'danger')
        return render_template('index.html',
                             total_books=0,
                             available_books=0,
                             total_members=0,
                             active_transactions=0,
                             recent_transactions=[])

@app.route('/books')
def books():
    try:
        search = request.args.get('search', '')
        conn = get_db()
        cursor = conn.cursor()
        
        if search:
            cursor.execute('''
                SELECT * FROM books 
                WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? OR category LIKE ?
                ORDER BY title
            ''', (f'%{search}%', f'%{search}%', f'%{search}%', f'%{search}%'))
        else:
            cursor.execute('SELECT * FROM books ORDER BY title')
        
        books_list = cursor.fetchall()
        conn.close()
        
        return render_template('books.html', books=books_list, search=search)
    except Exception as e:
        flash(f'Error loading books: {str(e)}', 'danger')
        return render_template('books.html', books=[], search='')

@app.route('/books/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        try:
            title = request.form['title']
            author = request.form['author']
            isbn = request.form['isbn']
            category = request.form['category']
            total_copies = int(request.form['total_copies'])
            publication_year = int(request.form['publication_year'])
            
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO books (title, author, isbn, category, total_copies, available_copies, publication_year)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (title, author, isbn, category, total_copies, total_copies, publication_year))
            conn.commit()
            conn.close()
            
            flash('Book added successfully!', 'success')
            return redirect(url_for('books'))
        except sqlite3.IntegrityError:
            flash('ISBN already exists!', 'danger')
        except Exception as e:
            flash(f'Error adding book: {str(e)}', 'danger')
    
    return render_template('add_book.html')

@app.route('/books/edit/<int:book_id>', methods=['GET', 'POST'])
def edit_book(book_id):
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        try:
            title = request.form['title']
            author = request.form['author']
            isbn = request.form['isbn']
            category = request.form['category']
            total_copies = int(request.form['total_copies'])
            publication_year = int(request.form['publication_year'])
            
            cursor.execute('SELECT total_copies, available_copies FROM books WHERE book_id = ?', (book_id,))
            old_book = cursor.fetchone()
            issued_copies = old_book['total_copies'] - old_book['available_copies']
            new_available = total_copies - issued_copies
            
            if new_available < 0:
                flash('Total copies cannot be less than currently issued copies!', 'danger')
                return redirect(url_for('edit_book', book_id=book_id))
            
            cursor.execute('''
                UPDATE books 
                SET title=?, author=?, isbn=?, category=?, total_copies=?, available_copies=?, publication_year=?
                WHERE book_id=?
            ''', (title, author, isbn, category, total_copies, new_available, publication_year, book_id))
            conn.commit()
            conn.close()
            
            flash('Book updated successfully!', 'success')
            return redirect(url_for('books'))
        except sqlite3.IntegrityError:
            flash('ISBN already exists!', 'danger')
        except Exception as e:
            flash(f'Error updating book: {str(e)}', 'danger')
    
    cursor.execute('SELECT * FROM books WHERE book_id = ?', (book_id,))
    book = cursor.fetchone()
    conn.close()
    
    if not book:
        flash('Book not found!', 'danger')
        return redirect(url_for('books'))
    
    return render_template('edit_book.html', book=book)

@app.route('/books/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE book_id = ?', (book_id,))
        if cursor.fetchone()['count'] > 0:
            flash('Cannot delete book with transaction history!', 'danger')
        else:
            cursor.execute('DELETE FROM books WHERE book_id = ?', (book_id,))
            conn.commit()
            flash('Book deleted successfully!', 'success')
        
        conn.close()
    except Exception as e:
        flash(f'Error deleting book: {str(e)}', 'danger')
    
    return redirect(url_for('books'))

@app.route('/members')
def members():
    try:
        search = request.args.get('search', '')
        conn = get_db()
        cursor = conn.cursor()
        
        if search:
            cursor.execute('''
                SELECT * FROM members 
                WHERE name LIKE ? OR email LIKE ?
                ORDER BY name
            ''', (f'%{search}%', f'%{search}%'))
        else:
            cursor.execute('SELECT * FROM members ORDER BY name')
        
        members_list = cursor.fetchall()
        conn.close()
        
        return render_template('members.html', members=members_list, search=search)
    except Exception as e:
        flash(f'Error loading members: {str(e)}', 'danger')
        return render_template('members.html', members=[], search='')

@app.route('/members/add', methods=['GET', 'POST'])
def add_member():
    if request.method == 'POST':
        try:
            name = request.form['name']
            email = request.form['email']
            phone = request.form['phone']
            membership_date = datetime.now().strftime('%Y-%m-%d')
            
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO members (name, email, phone, membership_date, status)
                VALUES (?, ?, ?, ?, 'Active')
            ''', (name, email, phone, membership_date))
            conn.commit()
            conn.close()
            
            flash('Member registered successfully!', 'success')
            return redirect(url_for('members'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'danger')
        except Exception as e:
            flash(f'Error adding member: {str(e)}', 'danger')
    
    return render_template('add_member.html')

@app.route('/members/edit/<int:member_id>', methods=['GET', 'POST'])
def edit_member(member_id):
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        try:
            name = request.form['name']
            email = request.form['email']
            phone = request.form['phone']
            status = request.form['status']
            
            cursor.execute('''
                UPDATE members 
                SET name=?, email=?, phone=?, status=?
                WHERE member_id=?
            ''', (name, email, phone, status, member_id))
            conn.commit()
            conn.close()
            
            flash('Member updated successfully!', 'success')
            return redirect(url_for('members'))
        except sqlite3.IntegrityError:
            flash('Email already exists!', 'danger')
        except Exception as e:
            flash(f'Error updating member: {str(e)}', 'danger')
    
    cursor.execute('SELECT * FROM members WHERE member_id = ?', (member_id,))
    member = cursor.fetchone()
    conn.close()
    
    if not member:
        flash('Member not found!', 'danger')
        return redirect(url_for('members'))
    
    return render_template('edit_member.html', member=member)

@app.route('/members/delete/<int:member_id>', methods=['POST'])
def delete_member(member_id):
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE member_id = ?', (member_id,))
        if cursor.fetchone()['count'] > 0:
            flash('Cannot delete member with transaction history!', 'danger')
        else:
            cursor.execute('DELETE FROM members WHERE member_id = ?', (member_id,))
            conn.commit()
            flash('Member deleted successfully!', 'success')
        
        conn.close()
    except Exception as e:
        flash(f'Error deleting member: {str(e)}', 'danger')
    
    return redirect(url_for('members'))

@app.route('/issue', methods=['GET', 'POST'])
def issue_book():
    if request.method == 'POST':
        try:
            member_id = int(request.form['member_id'])
            book_id = int(request.form['book_id'])
            
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) as count FROM transactions WHERE member_id = ? AND status = "Issued"', (member_id,))
            if cursor.fetchone()['count'] >= 3:
                flash('Member already has 3 active books!', 'danger')
                conn.close()
                return redirect(url_for('issue_book'))
            
            cursor.execute('SELECT available_copies FROM books WHERE book_id = ?', (book_id,))
            book = cursor.fetchone()
            if not book or book['available_copies'] <= 0:
                flash('Book is not available!', 'danger')
                conn.close()
                return redirect(url_for('issue_book'))
            
            issue_date = datetime.now().strftime('%Y-%m-%d')
            due_date = (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO transactions (book_id, member_id, issue_date, due_date, status)
                VALUES (?, ?, ?, ?, 'Issued')
            ''', (book_id, member_id, issue_date, due_date))
            
            cursor.execute('UPDATE books SET available_copies = available_copies - 1 WHERE book_id = ?', (book_id,))
            
            conn.commit()
            conn.close()
            
            flash('Book issued successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error issuing book: {str(e)}', 'danger')
    
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM members WHERE status = "Active" ORDER BY name')
        members_list = cursor.fetchall()
        
        cursor.execute('SELECT * FROM books WHERE available_copies > 0 ORDER BY title')
        books_list = cursor.fetchall()
        
        conn.close()
        
        return render_template('issue_book.html', members=members_list, books=books_list)
    except Exception as e:
        flash(f'Error loading data: {str(e)}', 'danger')
        return render_template('issue_book.html', members=[], books=[])

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    if request.method == 'POST':
        try:
            transaction_id = int(request.form['transaction_id'])
            
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM transactions WHERE transaction_id = ?', (transaction_id,))
            transaction = cursor.fetchone()
            
            if not transaction:
                flash('Transaction not found!', 'danger')
                conn.close()
                return redirect(url_for('return_book'))
            
            return_date = datetime.now()
            due_date = datetime.strptime(transaction['due_date'], '%Y-%m-%d')
            fine_amount = 0
            
            if return_date > due_date:
                days_overdue = (return_date - due_date).days
                fine_amount = days_overdue * 10
            
            cursor.execute('''
                UPDATE transactions 
                SET return_date = ?, fine_amount = ?, status = 'Returned'
                WHERE transaction_id = ?
            ''', (return_date.strftime('%Y-%m-%d'), fine_amount, transaction_id))
            
            cursor.execute('UPDATE books SET available_copies = available_copies + 1 WHERE book_id = ?', (transaction['book_id'],))
            
            conn.commit()
            conn.close()
            
            if fine_amount > 0:
                flash(f'Book returned with fine: ₹{fine_amount}', 'warning')
            else:
                flash('Book returned successfully!', 'success')
            
            return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error returning book: {str(e)}', 'danger')
    
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.*, b.title, m.name 
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE t.status = 'Issued'
            ORDER BY t.due_date
        ''')
        issued_books = cursor.fetchall()
        
        conn.close()
        
        return render_template('return_book.html', issued_books=issued_books)
    except Exception as e:
        flash(f'Error loading data: {str(e)}', 'danger')
        return render_template('return_book.html', issued_books=[])

@app.route('/reports')
def reports():
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.title, b.author, COUNT(t.transaction_id) as borrow_count
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            GROUP BY b.book_id
            ORDER BY borrow_count DESC
            LIMIT 10
        ''')
        top_books = cursor.fetchall()
        
        cursor.execute('''
            SELECT m.name, m.email, COUNT(t.transaction_id) as active_count
            FROM transactions t
            JOIN members m ON t.member_id = m.member_id
            WHERE t.status = 'Issued'
            GROUP BY m.member_id
            ORDER BY active_count DESC
        ''')
        active_members = cursor.fetchall()
        
        cursor.execute('''
            SELECT t.*, b.title, m.name, m.email
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE t.status = 'Issued' AND t.due_date < date('now')
            ORDER BY t.due_date
        ''')
        overdue_books_raw = cursor.fetchall()
        
        overdue_books = []
        for book in overdue_books_raw:
            due_date = datetime.strptime(book['due_date'], '%Y-%m-%d')
            days_overdue = (datetime.now() - due_date).days
            fine = days_overdue * 10
            overdue_books.append({
                'transaction_id': book['transaction_id'],
                'title': book['title'],
                'name': book['name'],
                'email': book['email'],
                'due_date': book['due_date'],
                'days_overdue': days_overdue,
                'fine': fine
            })
        
        cursor.execute('SELECT SUM(fine_amount) as total FROM transactions')
        total_fines = cursor.fetchone()['total'] or 0
        
        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM books
            GROUP BY category
            ORDER BY count DESC
        ''')
        books_by_category = cursor.fetchall()
        
        conn.close()
        
        return render_template('reports.html',
                             top_books=top_books,
                             active_members=active_members,
                             overdue_books=overdue_books,
                             total_fines=total_fines,
                             books_by_category=books_by_category)
    except Exception as e:
        flash(f'Error loading reports: {str(e)}', 'danger')
        return render_template('reports.html',
                             top_books=[],
                             active_members=[],
                             overdue_books=[],
                             total_fines=0,
                             books_by_category=[])

@app.route('/transactions')
def transactions():
    try:
        status_filter = request.args.get('status', '')
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        
        conn = get_db()
        cursor = conn.cursor()
        
        query = '''
            SELECT t.*, b.title, m.name 
            FROM transactions t
            JOIN books b ON t.book_id = b.book_id
            JOIN members m ON t.member_id = m.member_id
            WHERE 1=1
        '''
        params = []
        
        if status_filter:
            query += ' AND t.status = ?'
            params.append(status_filter)
        
        if start_date:
            query += ' AND t.issue_date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND t.issue_date <= ?'
            params.append(end_date)
        
        query += ' ORDER BY t.transaction_id DESC'
        
        cursor.execute(query, params)
        transactions_list = cursor.fetchall()
        
        conn.close()
        
        return render_template('transactions.html',
                             transactions=transactions_list,
                             status_filter=status_filter,
                             start_date=start_date,
                             end_date=end_date)
    except Exception as e:
        flash(f'Error loading transactions: {str(e)}', 'danger')
        return render_template('transactions.html',
                             transactions=[],
                             status_filter='',
                             start_date='',
                             end_date='')

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
