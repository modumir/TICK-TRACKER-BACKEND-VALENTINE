from sqlalchemy import create_engine

engine = create_engine("postgresql://postgres:admin@localhost:5432/ticks")


try:
    with engine.connect() as conn:
        print("Connected to PostgreSQL!")
    
except Exception as e:
    print("Error:", e)
