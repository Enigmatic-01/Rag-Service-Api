import requests
from flask import Blueprint, request, jsonify, session, redirect, current_app

from databases.auth_db import register as register_user
from databases.auth_db import login as login_user

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["POST"])
def auth_login():
    data = request.get_json()
    res = login_user(data)

    if isinstance(res, dict) and res.get("user"):
        session["user"] = {
            "id": res["user"]["id"],
            "email": res["user"]["email"]
        }
        print(session)
    return jsonify(res)


@auth.route("/register", methods=["POST"])
def auth_register():
    data = request.get_json()
    res = register_user(data)
    return jsonify(res)


@auth.route("/@me", methods=["GET"])
def auth_me():
    user = session.get("user")

    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify(user)


@auth.route("/logout", methods=["POST"])
def auth_logout():
    session.pop("user", None)
    return jsonify({"logout": "successful"})


@auth.route("/google/login", methods=["GET"])
def google_login():
    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        "?response_type=code"
        f"&client_id={current_app.config['GOOGLE_CLIENT_ID']}"
        f"&redirect_uri={current_app.config['GOOGLE_REDIRECT_URI']}"
        "&scope=openid%20email%20profile"
        "&access_type=offline"
        "&prompt=consent"
    )
    return redirect(google_auth_url)


@auth.route("/google/callback", methods=["GET"])
def google_callback():
    code = request.args.get("code")
    if not code:
        return jsonify({"error": "Authorization failed"}), 400

   
    token_response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": current_app.config['GOOGLE_CLIENT_ID'],
            "client_secret": current_app.config['GOOGLE_CLIENT_SECRET'],
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": current_app.config['GOOGLE_REDIRECT_URI'],
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    token_data = token_response.json()
    if "access_token" not in token_data:
        return jsonify({"error": "Token exchange failed"}), 400

    
    userinfo_response = requests.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {token_data['access_token']}"},
    )

    google_user = userinfo_response.json()
    email = google_user.get("email")
    name = google_user.get("name")

    if not email:
        return jsonify({"error": "Email not available"}), 400

    user = login_user({"email": email, "password": None})  # password ignored for Google users
    if user.get("error"):
        import secrets
        random_password = secrets.token_hex(16)
        user = register_user({
            "email": email,
            "password": random_password,
            "name": name
        })

    
    session["user"] = {
        "email": email,
        "name": name
    }

    return jsonify({
        "user": {
            "email": email,
            "name": name
        },
        "message": "Google login successful"
    })
