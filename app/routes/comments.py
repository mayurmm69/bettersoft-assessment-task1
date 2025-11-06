from flask import Blueprint, request, jsonify, abort
from sqlalchemy.exc import IntegrityError
from ..extensions import db
from ..models import Comment, Task
from ..schemas import CommentSchema

comments_bp = Blueprint("comments", __name__)
comment_schema = CommentSchema()
comments_schema = CommentSchema(many=True)

def get_task_or_404(task_id: int) -> Task:
    task = Task.query.get(task_id)
    if not task:
        abort(404, description=f"Task {task_id} not found")
    return task

@comments_bp.post("/tasks/<int:task_id>/comments")
def create_comment(task_id):
    get_task_or_404(task_id)
    payload = request.get_json(silent=True) or {}
    data = {**payload, "task_id": task_id}
    comment = comment_schema.load(data)  # validates
    db.session.add(comment)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        abort(400, description="Invalid task_id or payload")
    return comment_schema.jsonify(comment), 201

@comments_bp.get("/tasks/<int:task_id>/comments")
def list_comments(task_id):
    get_task_or_404(task_id)
    q = Comment.query.filter_by(task_id=task_id).order_by(Comment.created_at.asc())
    return comments_schema.jsonify(q.all()), 200

@comments_bp.patch("/comments/<int:comment_id>")
def update_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id, description=f"Comment {comment_id} not found")
    payload = request.get_json(silent=True) or {}
    if not payload:
        abort(400, description="No fields to update")
    # Only allow author/content
    if "author" in payload:
        comment.author = payload["author"]
    if "content" in payload:
        comment.content = payload["content"]
    # Validate using schema (will raise on bad content/author)
    comment_schema.load(
        {"task_id": comment.task_id, "author": comment.author, "content": comment.content},
        partial=("author" not in payload or "content" not in payload)
    )
    db.session.commit()
    return comment_schema.jsonify(comment), 200

@comments_bp.delete("/comments/<int:comment_id>")
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id, description=f"Comment {comment_id} not found")
    db.session.delete(comment)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200
