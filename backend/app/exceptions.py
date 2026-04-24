from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from fastapi import Request


class NotFoundError(HTTPException):
    """资源未找到异常（404）"""

    def __init__(self, detail: str = "资源未找到"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class ForbiddenError(HTTPException):
    """无权访问异常（403）"""

    def __init__(self, detail: str = "无权访问"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class BadRequestError(HTTPException):
    """请求参数错误异常（400）"""

    def __init__(self, detail: str = "请求参数错误"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class UnauthorizedError(HTTPException):
    """未授权异常（401）"""

    def __init__(self, detail: str = "未授权"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器，捕获未处理的异常并返回统一格式的错误响应"""
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误", "message": str(exc) if True else "Internal Server Error"}
    )
