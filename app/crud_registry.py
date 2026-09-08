import pymysql


async def insert_registry(table_name: str, database_name: str, description: str = None):
    conn = None
    try:
        conn = pymysql.connect(
            host="localhost",
            port=3307,
            user="root",
            password="learn123",
            database="lab",
            cursorclass=pymysql.cursors.DictCursor
        )
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO table_registry (table_name,database_name,description) VALUES (%s,%s,%s)", (table_name, database_name, description))
            conn.commit()
        return "插入成功"
    except pymysql.MySQLError as e:
        return f"SQL 执行出错: {e}"
    finally:
        if conn:
            conn.close()


async def get_registry(table_name: str):
    conn = None
    try:
        conn = pymysql.connect(
            host="localhost",
            port=3307,
            user="root",
            password="learn123",
            database="lab",
            cursorclass=pymysql.cursors.DictCursor
        )
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM table_registry WHERE table_name = %s", (table_name,))
            result = cursor.fetchone()
        return result
    except pymysql.MySQLError as e:
        return f"SQL 执行出错: {e}"
    finally:
        if conn:
            conn.close()


async def update_registry(table_name: str, **kwargs):
    conn = None
    try:
        conn = pymysql.connect(
            host="localhost",
            port=3307,
            user="root",
            password="learn123",
            database="lab",
            cursorclass=pymysql.cursors.DictCursor
        )
        with conn.cursor() as cursor:
            set_clause = ", ".join(f"{key} = %s" for key in kwargs.keys())
            values = list(kwargs.values())
            values.append(table_name)
            sql = f"UPDATE table_registry SET {set_clause} WHERE table_name = %s"
            cursor.execute(sql, values)
            conn.commit()
        return "更新成功"
    except pymysql.MySQLError as e:
        return f"SQL 执行出错: {e}"
    finally:
        if conn:
            conn.close()


async def soft_delete(table_name: str):
    conn = None
    try:
        conn = pymysql.connect(
            host="localhost",
            port=3307,
            user="root",
            password="learn123",
            database="lab",
            cursorclass=pymysql.cursors.DictCursor
        )
        with conn.cursor() as cursor:
            cursor.execute("UPDATE table_registry SET is_active = 0 WHERE table_name = %s", (table_name,))
            conn.commit()
        return "删除成功"
    except pymysql.MySQLError as e:
        return f"SQL 执行出错: {e}"
    finally:
        if conn:
            conn.close()
