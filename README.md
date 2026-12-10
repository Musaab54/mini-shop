Mini Shop

A Flask-based e-commerce application built as a practical learning project for Web Application Security and Penetration Testing.

Features

User registration and login.

Password hashing.

Product listing and order management.

REST API endpoints.

Session-based authentication.

CSRF protection.

Input validation.

Rate limiting.

Security headers and Content Security Policy (CSP).

Technologies Used

Python

Flask

SQLite

HTML, CSS, JavaScript

Flask-Limiter

Installation

Clone the repository:

git clone https://github.com/Musaab54/mini-shop.git
cd mini-shop

Create and activate a virtual environment:

python3 -m venv venv
source venv/bin/activate

Install dependencies:

pip install Flask Flask-Limiter python-dotenv

Configure your environment variables in a .env file:

SECRET_KEY=your-secret-key

Initialize the database:

python init_db.py

Run the application:

python app.py

Open the application at:

http://127.0.0.1:5000

Security Testing

This project is used as a hands-on environment for learning and practicing web application security testing.

Topics include authentication, authorization, CSRF, API security, input validation, and security misconfigurations.

Disclaimer

This project is intended for educational purposes and authorized security testing only.
