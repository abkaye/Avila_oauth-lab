from flask import Flask, redirect, url_for, session, jsonify
from authlib.integrations.flask_client import OAuth

app = Flask(__name__)
# A random secret key used by Flask to securely sign session cookies
app.secret_key = "LAB_SECRET_KEY_GOES_HERE"

oauth = OAuth(app)

# Configure GitHub OAuth client
github = oauth.register(
    name='github',
    client_id='Ov23liPkWCGfDCS5z3ty',         
    client_secret='9836b772f2fae5895323312c45d23a78ac4bc1f2', 
    access_token_url='https://github.com/login/oauth/access_token',
    authorize_url='https://github.com/login/oauth/authorize',
    api_base_url='https://api.github.com/',
    client_kwargs={'scope': 'user:email'},
)

# iii. Create Login Route
@app.route('/login')
def login():
    # Redirects the user to the GitHub login authorization interface
    return github.authorize_redirect(url_for('callback', _external=True))

# iv. Create Callback Route
@app.route('/callback')
def callback():
    # Exchange the temporary code from GitHub for an access token
    token = github.authorize_access_token()
    # Fetch user data from the GitHub API using the access token
    resp = github.get('user')
    user_info = resp.json()

    # Save the user payload inside the Flask session storage
    session['user'] = user_info
    return redirect(url_for('profile'))

# v. Create Protected API
@app.route('/profile')
def profile():
    # If the user is not in the session cookie, block them
    if 'user' not in session:
        return jsonify({"error": "Unauthorized Access"}), 401
    
    return jsonify({
        "message": "Welcome to your profile!",
        "user_data": session['user']
    })

# vi. Logout Route
@app.route('/logout')
def logout():
    # Remove user payload from the session
    session.pop('user', None)
    return jsonify({"message": "Successfully logged out. Session cleared."})

# VII. BONUS CHALLENGE: Protected Data Route
@app.route('/api/secure-data')
def secure_data():
    if 'user' not in session:
        return jsonify({"error": "Access Denied. Valid OAuth session required."}), 401
        
    return jsonify({
        "status": "Success",
        "confidential_payload": {
            "project_codename": "Operation Nebula",
            "server_status": "Healthy",
            "api_integration_tier": "Intermediate-Level-Pass"
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)