from repository.task_repository import TaskRepository

class TaskService:

    @staticmethod
    def create_task(task):
        if TaskRepository.exists(task.id):
            raise ValueError("Task already exists")

        for dep in task.dependencies:
            if not TaskRepository.exists(dep):
                raise ValueError(f"Dependency {dep} does not exist")

        TaskRepository.create(task)

    @staticmethod
    def get_task(task_id: str):
        return TaskRepository.get(task_id)

    @staticmethod
    def list_tasks():
        return TaskRepository.list_all()
