
# Mini Shop

A Flask-based e-commerce web application built as a hands-on project to learn and practice **Web Application Security** and **Penetration Testing**.

## Overview

Mini Shop provides basic e-commerce functionality, including user authentication, product browsing, and order management.

The project also serves as a practical environment for implementing and testing common web security protections.

## Features

- User registration and login
- Password hashing
- Product listing and order management
- REST API endpoints
- Session-based authentication
- CSRF protection
- Input validation
- Rate limiting
- Security headers
- Content Security Policy (CSP)

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend |
| Flask | Web framework |
| SQLite | Database |
| HTML & CSS | Frontend |
| JavaScript | Client-side functionality |
| Flask-Limiter | Rate limiting |

## Security

Security concepts implemented and explored in this project:

- Authentication and session management
- Password security
- Cross-Site Request Forgery (CSRF) protection
- Input validation
- API security
- Security headers and CSP
- Rate limiting

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Musaab54/mini-shop.git
cd mini-shop
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install Flask Flask-Limiter python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project directory:

```env
SECRET_KEY=your-secret-key
```

Use a strong, randomly generated secret key.

### 5. Initialize the database

```bash
python init_db.py
```

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## Disclaimer

This project is intended for educational purposes and authorized security testing only.
