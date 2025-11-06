from flask import Blueprint, request, jsonify, abort
from ..extensions import db
from ..models import Task
from ..schemas import TaskSchema

tasks_bp = Blueprint("tasks", __name__)
task_schema = TaskSchema()
tasks_schema = TaskSchema(many=True)

@tasks_bp.post("/tasks")
def create_task():
    payload = request.get_json(silent=True) or {}
    task = task_schema.load(payload)
    db.session.add(task)
    db.session.commit()
    return task_schema.jsonify(task), 201

@tasks_bp.get("/tasks")
def list_tasks():
    return tasks_schema.jsonify(Task.query.order_by(Task.created_at.asc()).all()), 200
