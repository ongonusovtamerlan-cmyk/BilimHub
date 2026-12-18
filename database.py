import os
import psycopg2
from contextlib import contextmanager, closing
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


@contextmanager
def db_cursor():
    with closing(get_connection()) as conn:
        with conn:
            with conn.cursor() as cursor:
                yield cursor


if __name__ == "__main__":
    try:
        with db_cursor() as cursor:
            cursor.execute("SELECT 1")
        print("PostgreSQL успешно подключён!")
    except psycopg2.Error as error:
        print("Ошибка подключения:", error)
