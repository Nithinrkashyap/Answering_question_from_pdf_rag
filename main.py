import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="conf/.env")
print(os.getenv("OPENAIAPIKEY"))

print(os.getenv("MYSQL_USER"))