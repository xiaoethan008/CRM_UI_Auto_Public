from contextlib import closing

import pymysql


def get_mysql_connection(db_config: dict):
    return pymysql.connect(
        host=db_config["host"],
        port=int(db_config.get("port", 3306)),
        user=db_config["username"],
        password=db_config["password"],
        database=db_config["db_name"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def fetch_one(db_config: dict, sql: str, params=None):
    with closing(get_mysql_connection(db_config)) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()


def fetch_all(db_config: dict, sql: str, params=None):
    with closing(get_mysql_connection(db_config)) as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()


def execute_sql(db_config: dict, sql: str, params=None) -> int:
    with closing(get_mysql_connection(db_config)) as connection:
        with connection.cursor() as cursor:
            affected_rows = cursor.execute(sql, params)
        connection.commit()
        return affected_rows
