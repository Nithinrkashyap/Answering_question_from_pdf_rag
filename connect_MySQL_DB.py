
import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv(dotenv_path="conf/.env")
print(os.getenv("MYSQL_USER"))
print(os.getenv("MYSQL_PASSWORD"))
print(os.getenv("MYSQL_DATABASE"))

try:
    connection = mysql.connector.connect(
    host='localhost',
    user =os.getenv('MYSQL_USER'),
    password =os.getenv('MYSQL_PASSWORD'),
    database = os.getenv('MYSQL_DATABASE')
)
    print("Connected to Mysql")
    # mycursor = connection.cursor(dictionary=True)
    # mycursor.execute(
    #     """
    #         SELECT QUESTION,ANSWER
    #         FROM `nodejs.pdf`
    #         """
    # )
    # rows = mycursor.fetchall()
    # print("Rows: ", rows)


    # mycursor.execute(
    #     """
    #     SELECT table_name
    #     FROM information_schema.tables
    #     WHERE table_schema = %s and table_type ='BASE TABLE'
    #     ORDER BY table_name
    #     """,(os.getenv('MYSQL_DATABASE'),)
    # )
    # tables = mycursor.fetchall()
    # print("Tables: ", tables)
    # for table in tables:
    #     print("Table name: ", table['TABLE_NAME'])


    # for row in mycursor.fetchall():
    #     print(row['TABLE_NAME'])
    #     mycursor.execute(
    #         f"""
    #         SELECT * FROM `{row['TABLE_NAME']}`
    #         """
    #     )
    #     print("Fetch all rows: ", mycursor.fetchall(), "\n")
    #     rows =mycursor.fetchall()
    #     # print("rows: ", rows, "\n")
    #     count=1;
    #     for row in rows:
    #         # print(f"row {count}: ","\n")
    #         # print(row['QUESTION'])
    #         # print(row['ANSWER'])
    #         # print(row['SYSTEM_PROMPT'])
    #         count +=1

except mysql.connector.Error as error:
    print('Error is: ',error)

finally:
    connection.close()