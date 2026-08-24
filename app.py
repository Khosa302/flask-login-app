from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'super-secret-key-12345')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please login to access this page.'
login_manager.login_message_category = 'warning'

# ==================== DATABASE ====================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== STYLES ====================
BASE_STYLE = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        min-height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 20px;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 24px;
        padding: 50px 40px;
        width: 100%;
        max-width: 420px;
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.4);
        animation: slideUp 0.6s ease-out;
    }
    @keyframes slideUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .logo { text-align: center; margin-bottom: 10px; font-size: 48px; }
    h2 { color: #fff; text-align: center; font-size: 28px; font-weight: 600; margin-bottom: 8px; }
    .subtitle { color: rgba(255,255,255,0.5); text-align: center; font-size: 14px; margin-bottom: 35px; }
    .input-group { margin-bottom: 22px; position: relative; }
    .input-group label { display: block; color: rgba(255,255,255,0.7); font-size: 13px; font-weight: 500; margin-bottom: 8px; margin-left: 4px; }
    .input-group input {
        width: 100%; padding: 14px 18px;
        background: rgba(255,255,255,0.07);
        border: 2px solid rgba(255,255,255,0.1);
        border-radius: 14px; color: #fff;
        font-size: 15px; font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
    }
    .input-group input::placeholder { color: rgba(255,255,255,0.25); }
    .input-group input:focus {
        outline: none; border-color: #e94560;
        background: rgba(255,255,255,0.1);
        box-shadow: 0 0 20px rgba(233, 69, 96, 0.15);
    }
    .btn {
        width: 100%; padding: 15px;
        background: linear-gradient(135deg, #e94560 0%, #ff6b6b 100%);
        color: #fff; border: none; border-radius: 14px;
        font-size: 16px; font-weight: 600; font-family: 'Poppins', sans-serif;
        cursor: pointer; transition: all 0.3s ease;
        margin-top: 10px; box-shadow: 0 10px 30px rgba(233, 69, 96, 0.3);
    }
    .btn:hover { transform: translateY(-3px); box-shadow: 0 15px 40px rgba(233, 69, 96, 0.4); }
    .btn:active { transform: translateY(0); }
    .link-text { text-align: center; margin-top: 25px; color: rgba(255,255,255,0.5); font-size: 14px; }
    .link-text a { color: #e94560; text-decoration: none; font-weight: 600; transition: color 0.3s; }
    .link-text a:hover { color: #ff6b6b; text-decoration: underline; }
    .alert {
        padding: 14px 18px; border-radius: 12px; margin-bottom: 22px;
        font-size: 14px; font-weight: 500; animation: shake 0.4s ease;
    }
    @keyframes shake { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }
    .alert-success { background: rgba(46, 213, 115, 0.15); border: 1px solid rgba(46, 213, 115, 0.3); color: #2ed573; }
    .alert-danger { background: rgba(255, 71, 87, 0.15); border: 1px solid rgba(255, 71, 87, 0.3); color: #ff4757; }
    .alert-warning { background: rgba(255, 165, 2, 0.15); border: 1px solid rgba(255, 165, 2, 0.3); color: #ffa502; }
    .dashboard-card { max-width: 500px; }
    .profile-header { text-align: center; margin-bottom: 30px; }
    .avatar {
        width: 90px; height: 90px;
        background: linear-gradient(135deg, #e94560, #ff6b6b);
        border-radius: 50%; display: flex; align-items: center; justify-content: center;
        margin: 0 auto 18px; font-size: 40px;
        box-shadow: 0 10px 30px rgba(233, 69, 96, 0.3);
    }
    .profile-name { color: #fff; font-size: 24px; font-weight: 600; }
    .profile-email { color: rgba(255,255,255,0.5); font-size: 14px; margin-top: 4px; }
    .info-grid { display: grid; gap: 14px; margin-bottom: 25px; }
    .info-item {
        background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px; padding: 18px 20px;
        display: flex; align-items: center; gap: 15px; transition: all 0.3s;
    }
    .info-item:hover { background: rgba(255,255,255,0.08); transform: translateX(5px); }
    .info-icon {
        width: 44px; height: 44px; background: rgba(233, 69, 96, 0.15);
        border-radius: 12px; display: flex; align-items: center; justify-content: center;
        font-size: 20px; flex-shrink: 0;
    }
    .info-content h4 { color: rgba(255,255,255,0.5); font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
    .info-content p { color: #fff; font-size: 15px; font-weight: 500; }
    .btn-logout { background: rgba(255, 71, 87, 0.15); border: 1px solid rgba(255, 71, 87, 0.3); color: #ff4757; box-shadow: none; }
    .btn-logout:hover { background: rgba(255, 71, 87, 0.25); box-shadow: 0 10px 30px rgba(255, 71, 87, 0.2); }
    .footer-text { text-align: center; margin-top: 20px; color: rgba(255,255,255,0.3); font-size: 12px; }
</style>
"""

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | SecureAuth</title>
    """ + BASE_STYLE + """
</head>
<body>
    <div class="glass-card">
        <div class="logo">&#128274;</div>
        <h2>Welcome Back</h2>
        <p class="subtitle">Enter your credentials to access your account</p>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        <form method="POST" action="{{ url_for('login') }}">
            <div class="input-group">
                <label>Email Address</label>
                <input type="email" name="email" placeholder="name@example.com" required>
            </div>
            <div class="input-group">
                <label>Password</label>
                <input type="password" name="password" placeholder="••••••••" required>
            </div>
            <button type="submit" class="btn">Sign In</button>
        </form>
        <div class="link-text">
            Don't have an account? <a href="{{ url_for('register') }}">Create one</a>
        </div>
    </div>
</body>
</html>
"""

REGISTER_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register | SecureAuth</title>
    """ + BASE_STYLE + """
</head>
<body>
    <div class="glass-card">
        <div class="logo">&#128221;</div>
        <h2>Create Account</h2>
        <p class="subtitle">Join us today — it's free and quick</p>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        <form method="POST" action="{{ url_for('register') }}">
            <div class="input-group">
                <label>Username</label>
                <input type="text" name="username" placeholder="johndoe" required minlength="3" maxlength="20">
            </div>
            <div class="input-group">
                <label>Email Address</label>
                <input type="email" name="email" placeholder="name@example.com" required>
            </div>
            <div class="input-group">
                <label>Password</label>
                <input type="password" name="password" placeholder="Min 6 characters" required minlength="6">
            </div>
            <button type="submit" class="btn">Create Account</button>
        </form>
        <div class="link-text">
            Already have an account? <a href="{{ url_for('login') }}">Sign in</a>
        </div>
    </div>
</body>
</html>
"""

DASHBOARD_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard | SecureAuth</title>
    """ + BASE_STYLE + """
</head>
<body>
    <div class="glass-card dashboard-card">
        <div class="profile-header">
            <div class="avatar">&#128100;</div>
            <div class="profile-name">{{ current_user.username }}</div>
            <div class="profile-email">{{ current_user.email }}</div>
        </div>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        <div class="info-grid">
            <div class="info-item">
                <div class="info-icon">&#127380;</div>
                <div class="info-content"><h4>User ID</h4><p>#{{ current_user.id }}</p></div>
            </div>
            <div class="info-item">
                <div class="info-icon">&#128231;</div>
                <div class="info-content"><h4>Email</h4><p>{{ current_user.email }}</p></div>
            </div>
            <div class="info-item">
                <div class="info-icon">&#128274;</div>
                <div class="info-content"><h4>Security</h4><p>Password hashed with bcrypt</p></div>
            </div>
            <div class="info-item">
                <div class="info-icon">&#9989;</div>
                <div class="info-content"><h4>Status</h4><p>Active & Verified</p></div>
            </div>
        </div>
        <a href="{{ url_for('logout') }}"><button class="btn btn-logout">Logout</button></a>
        <div class="footer-text">SecureAuth v1.0 &bull; Built with Flask</div>
    </div>
</body>
</html>
"""

# ==================== ROUTES ====================
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not email or not password:
            flash('Please fill in all fields.', 'danger')
            return redirect(url_for('login'))
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('login'))
    return render_template_string(LOGIN_PAGE)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not username or not email or not password:
            flash('Please fill in all fields.', 'danger')
            return redirect(url_for('register'))
        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'danger')
            return redirect(url_for('register'))
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('This email is already registered.', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('This username is already taken.', 'danger')
            return redirect(url_for('register'))
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, email=email, password=hashed_pw)
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Something went wrong. Please try again.', 'danger')
            return redirect(url_for('register'))
    return render_template_string(REGISTER_PAGE)

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template_string(DASHBOARD_PAGE)

@app.route('/logout')
@login_required
def logout():
    username = current_user.username
    logout_user()
    flash(f'Goodbye, {username}! You have been logged out.', 'success')
    return redirect(url_for('login'))

# ==================== INIT ====================
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
