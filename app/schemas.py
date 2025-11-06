from marshmallow import fields, validates, ValidationError
from .extensions import ma
from .models import Comment, Task

class CommentSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Comment
        include_fk = True
        load_instance = True
        ordered = True

    id = fields.Int(dump_only=True)
    task_id = fields.Int(required=True)
    author = fields.Str(allow_none=True)
    content = fields.Str(required=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @validates("content")
    def validate_content(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValidationError("content must be a non-empty string")
        if len(value) > 1000:
            raise ValidationError("content must be <= 1000 characters")

    @validates("author")
    def validate_author(self, value):
        if value is not None and len(value) > 120:
            raise ValidationError("author must be <= 120 characters")

class TaskSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Task
        load_instance = True
        ordered = True

    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    description = fields.Str(allow_none=True)
    created_at = fields.DateTime(dump_only=True)
