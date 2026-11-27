from sqlmodel import Session, SQLModel, create_engine

engine = create_engine("sqlite:///books.db", connect_args={"check_same_thread": False})


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
