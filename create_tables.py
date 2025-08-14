from bot.models import Base, engine
from bot.models import models

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Все таблицы успешно созданы.")
