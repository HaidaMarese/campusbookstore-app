from flask import Flask, render_template, request, redirect, url_for, flash, session
from db import get_connection
import os
from dotenv import load_dotenv
from functools import wraps

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "devsecret")


def render_demo_mode(page_title="CampusBookstore Demo Mode"):
    return render_template(
        "demo_mode.html",
        page_title=page_title
    )


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            flash("Access denied. Admins only.", "danger")
            return redirect(url_for("index"))

        return f(*args, **kwargs)
    return decorated_function


@app.route("/")
def index():
    conn = get_connection()

    if conn is None:
        return render_demo_mode("CampusBookstore Demo Mode")

    cursor = conn.cursor(dictionary=True)

    try:
        search = request.args.get("search", "").strip()

        cursor.execute("SELECT * FROM students ORDER BY student_id")
        students = cursor.fetchall()

        if search:
            cursor.execute("""
                SELECT b.book_id, b.title, b.author, b.price, b.stock, b.seller_id,
                       s.name AS seller_name
                FROM books b
                JOIN students s ON b.seller_id = s.student_id
                WHERE b.title LIKE %s OR b.author LIKE %s
                ORDER BY b.book_id
            """, (f"%{search}%", f"%{search}%"))
        else:
            cursor.execute("""
                SELECT b.book_id, b.title, b.author, b.price, b.stock, b.seller_id,
                       s.name AS seller_name
                FROM books b
                JOIN students s ON b.seller_id = s.student_id
                ORDER BY b.book_id
            """)

        books = cursor.fetchall()

        return render_template("index.html", students=students, books=books, search=search)

    except Exception as e:
        flash(f"Error loading homepage: {e}", "danger")
        return render_demo_mode("CampusBookstore Demo Mode")

    finally:
        cursor.close()
        conn.close()


@app.route("/buy", methods=["POST"])
def buy_book():
    conn = get_connection()

    if conn is None:
        flash("Database not available. Purchase is disabled in demo mode.", "danger")
        return redirect(url_for("index"))

    buyer_id = int(request.form["buyer_id"])
    book_id = int(request.form["book_id"])
    quantity = int(request.form.get("quantity", 1))

    conn.start_transaction()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT book_id, title, price, stock, seller_id
            FROM books
            WHERE book_id = %s
            FOR UPDATE
        """, (book_id,))
        book = cursor.fetchone()

        if not book:
            conn.rollback()
            flash("Error: Book not found.", "danger")
            return redirect(url_for("index"))

        cursor.execute("""
            SELECT student_id, name, balance
            FROM students
            WHERE student_id = %s
            FOR UPDATE
        """, (buyer_id,))
        buyer = cursor.fetchone()

        if not buyer:
            conn.rollback()
            flash("Error: Buyer not found.", "danger")
            return redirect(url_for("index"))

        seller_id = book["seller_id"]

        cursor.execute("""
            SELECT student_id, name, balance
            FROM students
            WHERE student_id = %s
            FOR UPDATE
        """, (seller_id,))
        seller = cursor.fetchone()

        if not seller:
            conn.rollback()
            flash("Error: Seller not found.", "danger")
            return redirect(url_for("index"))

        total_price = float(book["price"]) * quantity

        if book["stock"] < quantity:
            conn.rollback()
            flash("Error: Book is out of stock or not enough copies available.", "danger")
            return redirect(url_for("index"))

        if float(buyer["balance"]) < total_price:
            conn.rollback()
            flash("Error: Buyer has insufficient funds.", "danger")
            return redirect(url_for("index"))

        cursor.execute(
            "UPDATE books SET stock = stock - %s WHERE book_id = %s",
            (quantity, book_id)
        )

        cursor.execute(
            "UPDATE students SET balance = balance - %s WHERE student_id = %s",
            (total_price, buyer_id)
        )

        cursor.execute(
            "UPDATE students SET balance = balance + %s WHERE student_id = %s",
            (total_price, seller_id)
        )

        cursor.execute("""
            INSERT INTO orders (buyer_id, total_amount, status)
            VALUES (%s, %s, 'completed')
        """, (buyer_id, total_price))
        order_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO order_items (order_id, book_id, quantity, unit_price)
            VALUES (%s, %s, %s, %s)
        """, (order_id, book_id, quantity, book["price"]))

        cursor.execute("""
            INSERT INTO transaction_log (student_id, action_type, amount, notes)
            VALUES (%s, 'PURCHASE', %s, %s)
        """, (
            buyer_id,
            total_price,
            f"Purchased {quantity} copy/copies of {book['title']}"
        ))

        cursor.execute("""
            INSERT INTO transaction_log (student_id, action_type, amount, notes)
            VALUES (%s, 'SALE', %s, %s)
        """, (
            seller_id,
            total_price,
            f"Sold {quantity} copy/copies of {book['title']} to buyer #{buyer_id}"
        ))

        conn.commit()
        flash("Success: Order completed safely.", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Transaction failed and was rolled back: {str(e)}", "danger")

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("index"))


@app.route("/history")
@login_required
def history():
    conn = get_connection()

    if conn is None:
        return render_demo_mode("Transaction History - Demo Mode")

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT t.log_id, t.student_id, s.name, t.action_type, t.amount, t.log_time, t.notes
            FROM transaction_log t
            JOIN students s ON t.student_id = s.student_id
            ORDER BY t.log_time DESC
        """)
        logs = cursor.fetchall()

        return render_template("history.html", logs=logs)

    except Exception as e:
        flash(f"Error loading history page: {e}", "danger")
        return render_demo_mode("Transaction History - Demo Mode")

    finally:
        cursor.close()
        conn.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_connection()

        if conn is None:
            flash("Database not available. Login is disabled in demo mode.", "danger")
            return redirect(url_for("login"))

        username = request.form["username"].strip()
        password = request.form["password"].strip()

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT * FROM users
                WHERE username = %s AND password = %s
            """, (username, password))
            user = cursor.fetchone()

            if user:
                session["user"] = user["username"]
                session["role"] = user["role"]
                flash(f"Welcome, {user['username']}!", "success")
                return redirect(url_for("index"))
            else:
                flash("Invalid login credentials.", "danger")

        except Exception as e:
            flash(f"Login failed: {str(e)}", "danger")

        finally:
            cursor.close()
            conn.close()

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin():
    conn = get_connection()

    if conn is None:
        return render_demo_mode("Admin Dashboard - Demo Mode")

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM students ORDER BY student_id")
        students = cursor.fetchall()

        cursor.execute("""
            SELECT b.book_id, b.title, b.author, b.price, b.stock, s.name AS seller_name
            FROM books b
            JOIN students s ON b.seller_id = s.student_id
            ORDER BY b.book_id
        """)
        books = cursor.fetchall()

        cursor.execute("SELECT * FROM orders ORDER BY order_date DESC")
        orders = cursor.fetchall()

        cursor.execute("""
            SELECT t.log_id, s.name, t.action_type, t.amount, t.log_time, t.notes
            FROM transaction_log t
            JOIN students s ON t.student_id = s.student_id
            ORDER BY t.log_time DESC
        """)
        logs = cursor.fetchall()

        cursor.execute("""
            SELECT name, balance
            FROM students
            ORDER BY student_id
        """)
        balance_rows = cursor.fetchall()

        cursor.execute("""
            SELECT title, stock
            FROM books
            ORDER BY book_id
        """)
        stock_rows = cursor.fetchall()

        student_names = [row["name"] for row in balance_rows]
        student_balances = [float(row["balance"]) for row in balance_rows]

        book_titles = [row["title"] for row in stock_rows]
        book_stocks = [int(row["stock"]) for row in stock_rows]

        return render_template(
            "admin.html",
            students=students,
            books=books,
            orders=orders,
            logs=logs,
            student_names=student_names,
            student_balances=student_balances,
            book_titles=book_titles,
            book_stocks=book_stocks
        )

    except Exception as e:
        flash(f"Error loading admin dashboard: {e}", "danger")
        return render_demo_mode("Admin Dashboard - Demo Mode")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)