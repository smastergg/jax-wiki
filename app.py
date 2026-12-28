"""jax Wiki 服务器端登录（Render Web Service 版）。

账号密码存放在环境变量 WIKI_USER / WIKI_PASSWORD 中，不出现在代码里。
未登录时只返回登录页，Wiki 内容不会发给访客。
"""
import os
import secrets

from flask import Flask, redirect, request, send_from_directory, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

LOGIN_PAGE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>jax 的 Wiki 知识库 · 登录</title>
<style>
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;background:#0f1115;color:#e8eaf0;display:flex;align-items:center;justify-content:center;min-height:100vh;padding:20px;box-sizing:border-box}
.box{background:#171a21;border:1px solid #262b36;border-radius:18px;padding:34px 30px;width:100%;max-width:380px;box-sizing:border-box}
h1{font-size:26px;margin:0 0 4px}.dot{color:#4ade80}
p{color:#9aa3b2;margin:0 0 22px}
label{display:block;font-size:14px;color:#9aa3b2;margin:14px 0 6px}
input{width:100%;padding:12px 14px;border-radius:11px;border:1px solid #262b36;background:#1e222c;color:#e8eaf0;font-size:16px;outline:none;box-sizing:border-box}
input:focus{border-color:#7c9cff}
button{width:100%;margin-top:22px;padding:13px;border:none;border-radius:11px;background:#7c9cff;color:#fff;font-size:16px;cursor:pointer}
.err{color:#f87171;font-size:14px;min-height:20px;margin-top:12px}
</style></head><body>
<form class="box" method="POST" action="/login">
<h1>jax 的 Wiki<span class="dot">.</span></h1>
<p>登录后查看知识库</p>
<label for="user">账号</label>
<input id="user" name="user" autocomplete="username" placeholder="账号" required>
<label for="pass">密码</label>
<input id="pass" name="pass" type="password" autocomplete="current-password" placeholder="密码" required>
<button type="submit">登录</button>
<div class="err">__ERROR__</div>
</form></body></html>"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user", "")
        password = request.form.get("pass", "")
        if user == os.environ.get("WIKI_USER") and secrets.compare_digest(
            password, os.environ.get("WIKI_PASSWORD", "")
        ):
            session["authed"] = True
            return redirect("/")
        return LOGIN_PAGE.replace("__ERROR__", "账号或密码不正确"), 401
    return LOGIN_PAGE.replace("__ERROR__", "")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
def index():
    if not session.get("authed"):
        return redirect("/login")
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
