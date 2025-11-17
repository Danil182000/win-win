from app.database.base import SessionLocal
from app.database.models import Task

def create_sample_data():
    """Создает тестовые задания"""
    db = SessionLocal()
    try:
        # Проверяем, есть ли уже задания
        existing_tasks = db.query(Task).count()
        if existing_tasks == 0:
            # Создаем тестовые задания
            tasks = [
                Task(
                    title="Подписка на канал Новости",
                    description="Подпишитесь на наш канал с новостями и получите 1 ⭐",
                    reward=1,
                    target_link="https://t.me/telegram",
                    channel_username="telegram"
                ),
                Task(
                    title="Подписка на канал Технологии", 
                    description="Подпишитесь на канал о технологиях и получите 1 ⭐",
                    reward=1,
                    target_link="https://t.me/telegram",
                    channel_username="telegram"
                ),
                Task(
                    title="Подписка на канал Разработка",
                    description="Подпишитесь на канал о разработке и получите 2 ⭐",
                    reward=2,
                    target_link="https://t.me/telegram",
                    channel_username="telegram"
                )
            ]
            db.add_all(tasks)
            db.commit()
            print("Тестовые задания созданы!")
        else:
            print("Задания уже существуют")
    except Exception as e:
        print(f"Ошибка при создании тестовых данных: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()