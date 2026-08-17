# Code ban đầu
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # sai ở đây
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

TOKENS = {
    "admin-token": {
        "username": "admin01",
        "role": "admin",
        "is_active": True,
    },
    "user-token": {
        "username": "student01",
        "role": "user",
        "is_active": True,
    },
    "locked-token": {
        "username": "locked01",
        "role": "user",
        "is_active": False,
    },
}


@app.middleware("http")
async def authentication_middleware(request, call_next):
    if "authorization" not in request.headers: # sai ở đây
        return JSONResponse(
            status_code=401,
            content={"detail": "Authorization header is required"},
        )

    response = await call_next(request)
    response.headers["X-System-Name"] = "Learning Management System"
    return response


def get_current_user(token: str = Depends(oauth2_scheme)):
    user = TOKENS.get(token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    return user


def require_admin(current_user: dict = Depends(get_current_user)):
    # Sai logic: user đang hoạt động cũng được đi tiếp.
    if current_user["role"] == "admin" or current_user["is_active"]:
        return current_user

    raise HTTPException(
        status_code=403,
        detail="Admin permission required",
    )


@app.get("/health")
def health_check():
    return {"status": "UP"}


@app.get("/courses")
def get_courses(current_user: dict = Depends(get_current_user)):
    return {
        "items": [
            {"id": 1, "name": "FastAPI Basic"},
            {"id": 2, "name": "FastAPI Security"},
        ]
    }


@app.delete("/admin/courses/{course_id}")
def delete_course(
    course_id: int,
    current_user: dict = Depends(require_admin),
):
    return {
        "message": f"Course {course_id} has been deleted",
        "deleted_by": current_user["username"],
    }


# Lỗi điều kiện phân quyền trong require_admin().
    # Lỗi ở: if current_user["role"] == "admin" or current_user["is_active"]
    # Tức là admin hoặc is_active thì đều được

# Lỗi Middleware yêu cầu Authorization với mọi request.
    # Lỗi ở: if "authorization" not in request.headers
    # Tức là tất cả request đều bắt buộc jwt

# Lỗi Middleware chặn phương thức OPTIONS.
    # Request không yêu cầu JWT nhưng dòng code sai từ trước đó yêu cầu JWT nên chặn OPTONS

# Lỗi cấu hình CORS cho phép mọi nguồn truy cập.
    # Lỗi ở: allow_origins=["*"]
    # Đây là cho phép mọi nguồn đều truy cập


# Phần 2. Sửa source code
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer


app = FastAPI()

ALLOWED_ORIGINS = ["http://localhost:3000", "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

TOKENS = {
    "admin-token": {
        "username": "admin01",
        "role": "admin",
        "is_active": True,
    },
    "user-token": {
        "username": "student01",
        "role": "user",
        "is_active": True,
    },
    "locked-token": {
        "username": "locked01",
        "role": "user",
        "is_active": False,
    },
}

@app.middleware("http")
async def authentication_middleware(request, call_next):
    if request.method == "OPTIONS": # Sửa ở đây
        response = await call_next(request)
        response.headers["X-System-Name"] = "Learning Management System"
        return response

    response = await call_next(request)

    response.headers["X-System-Name"] = "Learning Management System"

    return response

def get_current_user(token: str = Depends(oauth2_scheme)):
    user = TOKENS.get(token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    if user["is_active"] is False:
        raise HTTPException(
            status_code=403,
            detail="User account is inactive",
        )

    return user

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin": # Sửa ở đây
        raise HTTPException(
            status_code=403,
            detail="Admin permission required",
        )

    return current_user

@app.get("/health")
def health_check():
    return {
        "status": "UP"
    }

@app.get("/courses")
def get_courses(current_user: dict = Depends(get_current_user)):
    return {
        "items": [
            {"id": 1, "name": "FastAPI Basic"},
            {"id": 2, "name": "FastAPI Security"},
        ]
    }

@app.delete("/admin/courses/{course_id}")
def delete_course(
    course_id: int,
    current_user: dict = Depends(require_admin),
):
    return {
        "message": f"Course {course_id} has been deleted",
        "deleted_by": current_user["username"],
    }