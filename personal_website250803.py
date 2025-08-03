import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, session
import os
import secrets

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(16))

# 初始化 SQLite 数据库
def init_db():
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  sender_name TEXT NOT NULL,
                  message TEXT NOT NULL)''')
    conn.commit()
    conn.close()

init_db()

# 主页面 HTML 模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>个人技术咨询及项目外包网页</title>
    <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Roboto', sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
            background-color: #eceff1;
        }
        .nav {
            background-color: #1a237e;
            padding: 10px;
            border-radius: 8px;
        }
        .nav a {
            color: white;
            margin-right: 20px;
            text-decoration: none;
            font-weight: 700;
        }
        .nav a:hover {
            color: #00bcd4;
        }
        .header {
            text-align: center;
            padding: 30px;
            background-color: #1a237e;
            color: white;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .profile-photo {
            text-align: center;
            margin: 20px 0;
        }
        .profile-photo img {
            width: 160px;
            height: 160px;
            object-fit: cover;
            border-radius: 50%;
            border: 4px solid #1a237e;
        }
        .content {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 20px;
        }
        .main-content {
            background-color: #ffffff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .sidebar {
            background-color: #f5f5f5;
            padding: 20px;
            border-radius: 8px;
        }
        .contact-info, .portfolio {
            margin-top: 20px;
            padding: 15px;
            background-color: #e0f7fa;
            border-radius: 8px;
        }
        .form-container {
            margin-top: 20px;
            padding: 15px;
            background-color: #ffffff;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .form-container input, .form-container textarea {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #b0bec5;
            border-radius: 4px;
        }
        .form-container button {
            padding: 10px 20px;
            background-color: #00bcd4;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        .form-container button:hover {
            background-color: #00838f;
        }
        .messages {
            margin-top: 20px;
        }
        .message {
            padding: 10px;
            margin: 5px 0;
            background-color: #e0f7fa;
            border-left: 4px solid #00bcd4;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .social-icons img {
            width: 24px;
            margin-right: 10px;
        }
        .delete-btn {
            padding: 5px 10px;
            background-color: #ff4444;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        .delete-btn:hover {
            background-color: #cc0000;
        }
    </style>
</head>
<body>
    <div class="nav">
        <a href="{{ url_for('home') }}">主页</a>
        <a href="{{ url_for('about') }}">关于</a>
        {% if not session.get('developer') %}
            <a href="{{ url_for('login') }}">登录</a>
        {% else %}
            <a href="{{ url_for('logout') }}">登出</a>
        {% endif %}
    </div>
    <div class="header">
        <h1>{{ name }}</h1>
        <h3>{{ title }}</h3>
    </div>
    <div class="profile-photo">
        <img src="{{ photo_url }}" alt="个人照片">
    </div>
    <div class="content">
        <div class="main-content">
            <h2>关于我</h2>
            <p>{{ about }}</p>
            <h2>技能</h2>
            <ul>
                {% for skill in skills %}
                <li>{{ skill }}</li>
                {% endfor %}
            </ul>
            <div class="portfolio">
                <h2>作品集</h2>
                {% for project in portfolio %}
                <div>
                    <strong>{{ project.title }}</strong>: {{ project.description }}
                </div>
                {% endfor %}
            </div>
            <div class="form-container">
                <h2>留言</h2>
                <form method="POST" action="{{ url_for('home') }}">
                    <input type="text" name="sender_name" placeholder="您的姓名" required>
                    <textarea name="message" placeholder="您的留言" rows="4" required></textarea>
                    <button type="submit">提交</button>
                </form>
            </div>
            <div class="messages">
                <h2>留言列表</h2>
                {% if messages %}
                    {% for msg in messages %}
                    <div class="message">
                        <span><strong>{{ msg.sender_name }}:</strong> {{ msg.message }}</span>
                        {% if session.get('developer') %}
                        <form method="POST" action="{{ url_for('delete_message', msg_id=msg.id) }}" style="display: inline;">
                            <button class="delete-btn" type="submit">删除</button>
                        </form>
                        {% endif %}
                    </div>
                    {% endfor %}
                {% else %}
                    <p>暂无留言。</p>
                {% endif %}
            </div>
        </div>
        <div class="sidebar">
            <div class="contact-info">
                <h2>联系方式</h2>
                <p>邮箱: <a href="mailto:{{ email }}">{{ email }}</a></p>
                <p>bilibili个人网站: <a href="{{ website }}">{{ website }}</a></p>
                <p>其他链接:</p>
                <p class="social-icons">
                    <a href="{{ bilibili }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/bilibili.png" alt="Bilibili"></a>
                    <a href="{{ twitter }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/twitterx.png" alt="Twitter/X"></a>
                    <a href="{{ github }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/github.png" alt="GitHub"></a>
                </p>
            </div>
        </div>
    </div>
</body>
</html>
"""

# 关于页面模板
ABOUT_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>关于我</title>
    <style>
        body {
            font-family: 'Roboto', sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #eceff1;
        }
        .nav {
            background-color: #1a237e;
            padding: 10px;
            border-radius: 8px;
        }
        .nav a {
            color: white;
            margin-right: 20px;
            text-decoration: none;
            font-weight: 700;
        }
        .nav a:hover {
            color: #00bcd4;
        }
        .header {
            text-align: center;
            padding: 30px;
            background-color: #1a237e;
            color: white;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .profile-photo {
            text-align: center;
            margin: 20px 0;
        }
        .profile-photo img {
            width: 160px;
            height: 160px;
            border-radius: 50%;
            border: 4px solid #1a237e;
        }
    </style>
</head>
<body>
    <div class="nav">
        <a href="{{ url_for('home') }}">主页</a>
        <a href="{{ url_for('about') }}">关于</a>
        {% if not session.get('developer') %}
            <a href="{{ url_for('login') }}">登录</a>
        {% else %}
            <a href="{{ url_for('logout') }}">登出</a>
        {% endif %}
    </div>
    <div class="header">
        <h1>关于 {{ name }}</h1>
    </div>
    <div class="profile-photo">
        <img src="{{ photo_url }}" alt="个人照片">
    </div>
    <div>
        <h2>我的故事</h2>
        <p>{{ about }}</p>
        <h2>联系方式</h2>
        <p>邮箱: <a href="mailto:{{ email }}">{{ email }}</a></p>
        <p>bilibili网站: <a href="{{ website }}">{{ website }}</a></p>
        <p class="social-icons">
            <a href="{{ bilibili }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/bilibili.png" alt="Bilibili"></a>
            <a href="{{ twitter }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/twitterx.png" alt="Twitter/X"></a>
            <a href="{{ github }}"><img src="https://img.icons8.com/ios-filled/50/ffffff/github.png" alt="GitHub"></a>
        </p>
    </div>
</body>
</html>
"""

# 个人资料字典
profile = {
    'name': '麦克-REZ',
    'title': '技术咨询和项目外包承接介绍',
    'about': '航空航天工程师，研究方向为飞行器导航制导与控制，软件和算法开发者，接收技术咨询和项目外包承接，精通Matlab/Simulink，擅长使用C++、 Python 等进行飞控相关项目落地开发等。',
    'skills': ['MATLAB/Simulink', 'C++/C', 'Python', 'Github', 'JavaScript/HTML/CSS', 'Render'],
    'email': 'rez10000@163.com',
    'website': 'https://www.bilibili.com/?spm_id_from=333.851',
    'bilibili': 'https://www.bilibili.com',
    'twitter': 'https://x.com/Ren_enze',
    'github': 'https://github.com/Enze1996/The-PX4-controller-was-developed-independently-for-flight',
    'photo_url': 'https://i.postimg.cc/KvY9CZsY/20250306205107.jpg',
    'portfolio': [
        {'title': '项目一', 'description': '一个使用 Flask 开发的个人网页应用'},
        {'title': '项目二', 'description': '基于 React 的前端项目'},
        {'title': '项目3', 'description': '基于 Render 的后端项目'}
    ]
}

# 定义开发者凭证
DEVELOPER_CREDENTIALS = {'username': 'admin', 'password': 'h19960711'}

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        sender_name = request.form.get('sender_name')
        message = request.form.get('message')
        if sender_name and message:
            conn = sqlite3.connect('messages.db')
            c = conn.cursor()
            c.execute("INSERT INTO messages (sender_name, message) VALUES (?, ?)", (sender_name, message))
            conn.commit()
            conn.close()
        return redirect(url_for('home'))

    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute("SELECT id, sender_name, message FROM messages")
    messages = [{'id': row[0], 'sender_name': row[1], 'message': row[2]} for row in c.fetchall()]
    conn.close()

    context = profile.copy()
    context['messages'] = messages
    return render_template_string(HTML_TEMPLATE, **context)

@app.route('/delete/<int:msg_id>', methods=['POST'])
def delete_message(msg_id):
    if not session.get('developer'):
        return redirect(url_for('home'))
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/about')
def about():
    context = profile.copy()
    return render_template_string(ABOUT_TEMPLATE, **context)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == DEVELOPER_CREDENTIALS['username'] and password == DEVELOPER_CREDENTIALS['password']:
            session['developer'] = True
            return redirect(url_for('home'))
        else:
            return "登录失败，请检查用户名和密码。", 401
    return '''
    <form method="post">
        <input type="text" name="username" placeholder="用户名" required>
        <input type="password" name="password" placeholder="密码" required>
        <button type="submit">登录</button>
    </form>
    '''

@app.route('/logout')
def logout():
    session.pop('developer', None)
    return redirect(url_for('home'))

@app.before_request
def check_developer():
    if 'developer' not in session:
        session['developer'] = False

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)