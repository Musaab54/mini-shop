import sqlite3
import os
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import secrets
from dotenv import load_dotenv
from flask import Flask, render_template, jsonify, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[]
)

@app.after_request
def add_security_headers(response):
     # Prevent form  MIME sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
     # Preventt from Iframe
    response.headers["X-Frame-Options"] = "DENY"
     # Prevent from XSS
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' "
    )
     # Prevent from Leaking full url
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response

app.secret_key = os.environ.get("SECRET_KEY")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

def get_db_connection():
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    return connection

def generate_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]

app.jinja_env.globals["csrf_token"] = generate_csrf_token


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/products")
@limiter.limit("5 per minute")
def products():

    connection = get_db_connection()

    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    connection.close()

    return jsonify([dict(product) for product in products])

@app.route("/api/orders")
def api_orders():

    if "user_id" not in session:
        return jsonify({
            "error": "You must login first."
        }), 401

    connection = get_db_connection()

    try:
        orders = connection.execute(
            """
            SELECT
                orders.id,
                products.name,
                products.price,
                orders.quantity
            FROM orders
            JOIN products
            ON orders.product_id = products.id
            WHERE orders.user_id = ?
            """,
            (session["user_id"],)
        ).fetchall()

        return jsonify([
            dict(order)
            for order in orders
        ])

    finally:
        connection.close()

@app.route("/api/orders/<int:order_id>", methods=["GET", "DELETE"])
def api_order(order_id):

    if "user_id" not in session:
        return jsonify({"error": "You must login first."}), 401

    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT
            orders.id,
            orders.user_id,
            products.name,
            products.price,
            orders.quantity
        FROM orders
        JOIN products
        ON orders.product_id = products.id
        WHERE orders.id = ?
	AND orders.user_id = ?
        """,
        (order_id,session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return jsonify({"error": "Order not found"}), 404

      # DELETE
    if request.method == "DELETE":
        csrf_token = request.headers.get("X-CSRF-Token")

        if not csrf_token or csrf_token != session.get("csrf_token"):
            connection.close()
            return jsonify({"error": "Invalid CSRF token."}), 403

        connection.execute(
            """
            DELETE FROM orders
            WHERE id = ?
            AND user_id = ?
            """,
            (order_id, session["user_id"])
        )

        connection.commit()
        connection.close()

        return jsonify({"message": "Order deleted successfully"})

    connection.close()
    return jsonify(dict(order))

@app.route("/api/orders/<int:order_id>/delete", methods=["POST"])
def delete_order(order_id):

    if "user_id" not in session:
        return jsonify({"error": "You must login first."}), 401

    csrf_token = request.form.get("csrf_token")

    if not csrf_token or csrf_token != session.get("csrf_token"):
        return jsonify({"error": "Invalid CSRF token."}), 403

    connection = get_db_connection()

    order = connection.execute(
        """
        SELECT id
        FROM orders
        WHERE id = ?
        AND user_id = ?
        """,
        (order_id, session["user_id"])
    ).fetchone()

    if order is None:
        connection.close()
        return jsonify({"error": "Order not found"}), 404

    connection.execute(
        """
        DELETE FROM orders
        WHERE id = ?
        AND user_id = ?
        """,
        (order_id, session["user_id"])
    )

    connection.commit()
    connection.close()

    return jsonify({"message": "Order deleted successfully"})

@app.route("/product/<int:product_id>")
def product_details(product_id):

    connection = get_db_connection()

    product = connection.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    connection.close()

    if product is None:
        return "Product not found", 404

    return render_template(
        "product.html",
        product=product
    )

@app.route("/order", methods=["POST"])
def create_order():

    if "user_id" not in session:
        return "You must login first.", 401

    csrf_token = request.form.get("csrf_token")

    if not csrf_token or csrf_token != session.get("csrf_token"):
        return "Invalid CSRF token.", 403

    product_id = request.form["product_id"]
    quantity = request.form["quantity"]
    # Validate product_id
    try:
        product_id = int(product_id)
    except ValueError:
        return "Invalid product ID.", 400

    # Validate quantity
    try:
        quantity = int(quantity)
    except ValueError:
        return "Invalid quantity.", 400

    if quantity < 1 or quantity > 100:
        return "Quantity must be between 1 and 100.", 400

    connection = get_db_connection()

# Check if product exists
    product = connection.execute(
        "SELECT id FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()
    if product is None:
        connection.close()
        return "Product not found.", 404

    connection.execute(
        """
        INSERT INTO orders (user_id, product_id, quantity)
        VALUES (?, ?, ?)
        """,
        (
            session["user_id"],
            product_id,
            quantity
        )
    )

    connection.commit()
    connection.close()

    return "Order created successfully!"

@app.route("/orders")
def orders():

    if "user_id" not in session:
        return "You must login first.", 401

    connection = get_db_connection()

    orders = connection.execute(
        """
        SELECT
            orders.id,
            products.name,
            products.price,
            orders.quantity
        FROM orders
        JOIN products
        ON orders.product_id = products.id
        WHERE orders.user_id = ?
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    return render_template(
        "orders.html",
        orders=orders
    )

@app.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    password_hash = generate_password_hash(password)

    connection = get_db_connection()

    connection.execute(
        "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
        (username, email, password_hash)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    connection.close()

    if user and check_password_hash(user["password"], password): 
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return redirect(url_for("home"))

    return render_template("login.html",error="Invalid username or password"), 401




@app.route("/profile")
def profile():

    if "user_id" not in session:
        return "You must login first.", 401

    return render_template("profile.html")


@app.route("/logout", methods=["POST"])
def logout():

    csrf_token = request.form.get("csrf_token")

    if not csrf_token or csrf_token != session.get("csrf_token"):
        return "Invalid CSRF token.", 403

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=False)
