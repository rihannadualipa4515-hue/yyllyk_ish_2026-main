from .roles import is_teacher


def teacher_access(request):
    return {"is_teacher": is_teacher(request.user)}
