import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from pathlib import Path
load_dotenv(Path(__file__).with_name(".env"))
engine = create_engine(os.environ["DATABASE_URL"])

if __name__ == "__main__":
    with engine.connect() as conn:
        print(conn.execute(text("SELECT current_database()")).scalar())
        print("Database connected successfully!")
