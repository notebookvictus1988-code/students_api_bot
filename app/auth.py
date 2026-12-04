from fastapi import Header, HTTPException

# Oddiy junior misol (haqiqiy loyihada parollar hash qilinadi va bazada saqlanadi)
USERS = {
    "admin-key-123": {"username": "admin", "role": "admin"},
    "user-key-123": {"username": "student_user", "role": "viewer"},
}


def get_current_user(x_api_key: str | None = Header(default=None)):
    if not x_api_key or x_api_key not in USERS:
        raise HTTPException(status_code=401, detail="Login qilinmagan yoki kalit noto'g'ri")
    return USERS[x_api_key]


def require_admin(user=Header(default=None)):
    # Buni endpoint ichida get_current_user bilan ishlatamiz
    pass


def check_admin(current_user: dict):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Sizda bu amal uchun ruxsat yo'q")