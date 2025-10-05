from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from werkzeug.security import generate_password_hash, check_password_hash

# 初始化Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)  # 会话安全密钥，随机生成
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'  # SQLite数据库路径（自动生成）
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # 关闭冗余的数据库修改追踪

# 初始化数据库
db = SQLAlchemy(app)

# --------------------------
# 数据模型定义（数据库表结构）
# --------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)  # 唯一用户名，不可为空
    password_hash = db.Column(db.String(128), nullable=False)  # 密码哈希存储（不存明文）
    posts = db.relationship('Post', backref='author', lazy=True)  # 关联用户发布的所有文章

    # 密码加密方法
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    # 密码验证方法
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)  # 文章标题，不可为空
    content = db.Column(db.Text, nullable=False)  # 文章内容（长文本类型）
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)  # 发布时间（自动填充当前时间）
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # 关联文章作者

# 首次运行时创建数据库表（确保表结构存在）
with app.app_context():
    db.create_all()

# --------------------------
# 路由定义（页面访问逻辑）
# --------------------------
# 首页：展示所有文章（按发布时间倒序）
@app.route('/')
def home():
    posts = Post.query.order_by(Post.date_posted.desc()).all()
    return render_template('home.html', posts=posts)

# 文章详情页：通过文章ID查询单篇文章
@app.route('/post/<<int:post_id>')
def post(post_id):
    post = Post.query.get_or_404(post_id)  # 若ID不存在，返回404页面
    return render_template('post.html', post=post)

# 发布新文章：需登录，支持GET（访问页面）和POST（提交文章）
@app.route('/post/new', methods=['GET', 'POST'])
def new_post():
    # 未登录用户跳转至登录页
    if 'user_id' not in session:
        flash('请先登录才能发布文章', 'danger')
        return redirect(url_for('login'))
    
    # 表单提交（发布文章）
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        # 创建新文章并关联当前登录用户
        new_post = Post(title=title, content=content, user_id=session['user_id'])
        db.session.add(new_post)  # 添加到数据库会话
        db.session.commit()       # 提交会话（保存到数据库）
        flash('文章发布成功！', 'success')
        return redirect(url_for('home'))  # 发布后跳转回首页
    
    # GET请求：渲染发布文章页面
    return render_template('create_post.html', title='发布新文章')

# 编辑文章：仅文章作者可操作，支持GET（加载原内容）和POST（提交修改）
@app.route('/post/<<int:post_id>/update', methods=['GET', 'POST'])
def update_post(post_id):
    post = Post.query.get_or_404(post_id)
    # 验证权限：未登录 或 非文章作者，禁止编辑
    if 'user_id' not in session or post.author.id != session['user_id']:
        flash('没有权限修改这篇文章', 'danger')
        return redirect(url_for('home'))
    
    # 表单提交（保存修改）
    if request.method == 'POST':
        post.title = request.form['title']
        post.content = request.form['content']
        db.session.commit()  # 直接提交修改（无需add，已查询到实例）
        flash('文章更新成功！', 'success')
        return redirect(url_for('post', post_id=post.id))  # 跳转至修改后的文章详情页
    
    # GET请求：渲染编辑页面（携带原文章内容）
    return render_template('create_post.html', title='编辑文章', post=post)

# 删除文章：仅文章作者可操作，仅支持POST（避免误触发）
@app.route('/post/<<int:post_id>/delete', methods=['POST'])
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    # 验证权限：未登录 或 非文章作者，禁止删除
    if 'user_id' not in session or post.author.id != session['user_id']:
        flash('没有权限删除这篇文章', 'danger')
        return redirect(url_for('home'))
    
    # 删除文章并提交
    db.session.delete(post)
    db.session.commit()
    flash('文章已删除！', 'success')
    return redirect(url_for('home'))  # 删除后跳转回首页

# 用户注册：支持GET（访问页面）和POST（提交注册信息）
@app.route('/register', methods=['GET', 'POST'])
def register():
    # 表单提交（处理注册）
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # 检查用户名是否已被占用
        if User.query.filter_by(username=username).first():
            flash('用户名已被占用，请更换', 'danger')
            return redirect(url_for('register'))
        # 创建新用户（密码加密存储）
        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('注册成功，请登录', 'success')
        return redirect(url_for('login'))  # 注册后跳转至登录页
    
    # GET请求：渲染注册页面
    return render_template('register.html', title='用户注册')

# 用户登录：支持GET（访问页面）和POST（提交登录信息）
@app.route('/login', methods=['GET', 'POST'])
def login():
    # 表单提交（处理登录）
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # 查询用户并验证密码
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            # 登录成功：记录会话信息（用户ID和用户名）
            session['user_id'] = user.id
            session['username'] = user.username
            flash('登录成功！', 'success')
            return redirect(url_for('home'))  # 登录后跳转至首页
        else:
            flash('用户名或密码错误', 'danger')
    
    # GET请求：渲染登录页面
    return render_template('login.html', title='用户登录')

# 用户退出：清除会话信息
@app.route('/logout')
def logout():
    session.pop('user_id', None)  # 移除用户ID会话
    session.pop('username', None)  # 移除用户名会话
    flash('已成功退出登录', 'success')
    return redirect(url_for('home'))  # 退出后跳转至首页

# 本地运行入口（仅开发环境使用）
if __name__ == '__main__':
    app.run(debug=True)