from app.database.base import SessionLocal
from app.database.models import Task

def check_tasks():
    db = SessionLocal()
    try:
        tasks = db.query(Task).filter(Task.active == True).all()
        print(f"Найдено активных заданий: {len(tasks)}")
        
        for task in tasks:
            print(f"ID: {task.id}, Название: {task.title}, Награда: {task.reward}")
            
        return tasks
    finally:
        db.close()

if __name__ == "__main__":
    check_tasks()