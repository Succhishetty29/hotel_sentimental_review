import pymysql

try:
    connection = pymysql.connect(host='localhost', user='root', password='')
    with connection.cursor() as cursor:
        cursor.execute("CREATE DATABASE IF NOT EXISTS hotel_review_analysis")
    connection.close()
    print("Database created or already exists.")
except Exception as e:
    print(f"Error: {e}")
