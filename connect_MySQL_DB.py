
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
    mycursor = connection.cursor()
    # mycursor.execute(
    #     "CREATE TABLE TABLE2 (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255), age INT)"
    # )
    # mycursor.execute(
    #     'SHOW TABLES'
    # )
    
    # for x in mycursor:
    #     print('Cursor is :',mycursor)
    #     print(x)
    sql="INSERT INTO TABLE2 (name, age) VALUES (%s, %s)"
    
    val =("John", 30)
    mycursor.execute(sql, val)
    print(mycursor.rowcount, "record inserted.")
  

except mysql.connector.Error as error:
    print('Error is:',error)

finally:
    connection.close()