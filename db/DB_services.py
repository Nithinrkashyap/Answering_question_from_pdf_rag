import mysql.connector
import uuid
import os
from dotenv import load_dotenv



def GET_CONNECTION():
    return mysql.connector.connect(
         host = os.getenv('MYSQL_HOST'),
         user =os.getenv('MYSQL_USER'),
         password =os.getenv('MYSQL_PASSWORD'),
         database = os.getenv('MYSQL_DATABASE')
    )

def Insert_Table(MYSQL_CONNECTOR,File_name,User_question,AI_RESPONSE,system_prompt):

    try:
        MYSQL_CURSOR = MYSQL_CONNECTOR.cursor()
        query =f"""
        INSERT INTO `{File_name}`
        (FILE_ID, QUESTION, ANSWER, SYSTEM_PROMPT)
        VALUES 
        (%s,%s,%s,%s)
        """
        FILE_ID =str(uuid.uuid4())
        val =(FILE_ID, User_question, AI_RESPONSE, system_prompt)
        MYSQL_CURSOR.execute(query, val)
        print("Inserted FILE_ID:", FILE_ID, "Rowcount:", MYSQL_CURSOR.rowcount)
        MYSQL_CONNECTOR.commit()

    except mysql.connector.Error as error:
        print("Failed while inserting record into TABLE",error)

    finally:
        MYSQL_CURSOR.close()


def get_chat_messages_from_db(chat_History_messages:list[dict[str,str]]) ->list[dict[str,str]]:
    try:
        MYSQL_CONNECTOR = GET_CONNECTION()
        MYSQL_CURSOR = MYSQL_CONNECTOR.cursor(dictionary=True)
        SCHEMA =os.getenv("MYSQL_DATABASE")
        MYSQL_CURSOR.execute(
            """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = %s and table_type ='BASE TABLE'
        ORDER BY table_name
        """,
        (SCHEMA,)
        )
        chat_History_messages.clear()
        for row in MYSQL_CURSOR.fetchall():
            MYSQL_CURSOR.execute(
            f"""
            SELECT QUESTION,ANSWER,SYSTEM_PROMPT FROM `{row['TABLE_NAME']}`
            """
            )
            for row in MYSQL_CURSOR.fetchall():
                chat_History_messages.append(
                    {
                        "role":"system",
                        "content":row['SYSTEM_PROMPT']
                    }
                )
                
                chat_History_messages.append(
                    {
                        "role":"user",
                        "content":row['QUESTION']
                    }
                )
                chat_History_messages.append(
                    {
                        "role":"assistant",
                        "content":row['ANSWER']
                    }
                )
        print("Length of chat_History_messages in get_chat_messages_from_db :",len(chat_History_messages))


    except mysql.connector.Error as error:
        print("Failed to connect to MySQL:", error)
    finally:
        MYSQL_CONNECTOR.close()
        MYSQL_CURSOR.close()
    
    return chat_History_messages

def get_Tables_DB():

    try:
        MYSQL_CONNECTOR =GET_CONNECTION()
        MYSQL_CURSOR =MYSQL_CONNECTOR.cursor(dictionary=True)
        SCHEMA = os.getenv("MYSQL_DATABASE")
        MYSQL_CURSOR.execute(
             """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = %s and table_type ='BASE TABLE'
        ORDER BY table_name
        """,
        (SCHEMA,)
        )
        TABLES = MYSQL_CURSOR.fetchall()

        TABLES_NAME =[]
        for table in TABLES:
            TABLES_NAME.append(table['TABLE_NAME'])
        
        return TABLES_NAME
    
    except mysql.connector.Error as error:
        print("Failed to connect to MySQL:", error)
    finally:
        MYSQL_CONNECTOR.close()
        MYSQL_CURSOR.close()


def GET_CHAT_MESSAGES_FROM_TABLE(CHAT_MESSAGES,TABLE_NAME):
    try:
        print("GET_CHAT_MESSAGES_FROM_TABLE")
        print("host : ",os.getenv('MYSQL_HOST'))
        print("user : ",os.getenv("MYSQL_USER"))
        print("password : ",os.getenv("MYSQL_PASSWORD"))
        print("database : ",os.getenv("MYSQL_DATABASE"))

        TABLE_NAME = "`" + TABLE_NAME.replace("`", "``") + "`"
        MYSQL_CONNECTOR =GET_CONNECTION()
        MYSQL_CURSOR =MYSQL_CONNECTOR.cursor(dictionary=True)
        SCHEMA = os.getenv("MYSQL_DATABASE")
        MYSQL_CURSOR.execute(
            f"""
            SELECT QUESTION,ANSWER
            FROM {SCHEMA}.{TABLE_NAME}
            ORDER BY CREATED_AT ASC
            """
        )
        CHAT_MESSAGES=MYSQL_CURSOR.fetchall()
        return  CHAT_MESSAGES
        
    
    except mysql.connector.Error as error:
        print("Failed to connect to MySQL:", error)
        return []
    finally:
        MYSQL_CONNECTOR.close()
        MYSQL_CURSOR.close()