

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-70c0772d89c347978c3ebc5af995e9ae-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODExNzk1NjAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViNjkzLTI5MDEtNzk4ZC04Njk2LWQ1NTgwOGJiYTY5YiJdfSwicnciOnsibnMiOlsiMDE5ZWI2OTMtMjkwMS03OThkLTg2OTYtZDU1ODA4YmJhNjliIl19fSwicmlkIjoiZjZiM2I3MmItMTZiZS00OWJlLThlODgtODMyZDI5M2FlMWIzIn0.VYRbUg8zgwOOCxxyyNw7zYeLGXkaEYpjHa9RKou4We34NpKrMeud2wQxnqjnJki54wd2-ZIYN-dn-Z9r6TaiAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

