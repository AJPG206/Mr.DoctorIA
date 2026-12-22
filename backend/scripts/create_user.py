"""
Create a user, or change the password of an existing one

Run from the project root:
    python -m backend.scripts.create_user <username>

Creates the database tables if they do not exist yet.
"""

import argparse
import sys
from getpass import getpass

from backend.app.database import Base, SessionLocal, engine
from backend.app.models.database_models import User
from backend.app.utils.security import PasswordManager

MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_BYTES = 72  # bcrypt limit


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Create a Mr.DoctorIA user")
    parser.add_argument("username")
    username = parser.parse_args(argv).username

    password = getpass("Contraseña: ")
    if len(password) < MIN_PASSWORD_LENGTH:
        print(f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
        return 1
    if len(password.encode()) > MAX_PASSWORD_BYTES:
        print(f"La contraseña no puede superar {MAX_PASSWORD_BYTES} bytes.")
        return 1
    if getpass("Repite la contraseña: ") != password:
        print("Las contraseñas no coinciden.")
        return 1

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            user = User(username=username)
            db.add(user)
        user.password_hash = PasswordManager.hash_password(password)
        user.is_active = True
        db.commit()
    print(f"Usuario '{username}' listo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
