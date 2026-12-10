import sqlite3
from werkzeug.security import generate_password_hash


connection = sqlite3.connect("database.db")

users = connection.execute(
    "SELECT id, username, password FROM users"
).fetchall()


for user in users:

    user_id = user[0]
    username = user[1]
    password = user[2]

    # Skip passwords that are already hashed
    if password.startswith("scrypt:"):

        print(f"{username}: already hashed")
        continue

    password_hash = generate_password_hash(password)

    connection.execute(
        "UPDATE users SET password = ? WHERE id = ?",
        (password_hash, user_id)
    )

    print(f"{username}: password migrated")


connection.commit()
connection.close()

print("Password migration completed.")

