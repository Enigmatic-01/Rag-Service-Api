from functools import wraps
from flask import session, jsonify

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = session.get("user")
        
        print(user)
        user_id = user["id"]

        if not user_id:
            return jsonify({"success": False, "error": "User not logged in"}), 401
        return f(*args, user_id=user_id, **kwargs)
    return decorated_function
