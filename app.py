from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from datetime import datetime
from utils.data_manager import load_users, save_users, load_policies, save_policies, load_acknowledgements, save_acknowledgements

app = Flask(__name__)
app.secret_key = os.urandom(24) # Used for session management

# --- Routes ---

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('policies'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('policies'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['is_admin'] = users[username].get('is_admin', False)
            flash('Logged in successfully!', 'success')
            if session['is_admin']:
                return redirect(url_for('admin'))
            else:
                return redirect(url_for('policies'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('policies'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        if username in users:
            flash('Username already exists. Please choose a different one.', 'danger')
        else:
            # Add the new user to the users dictionary
            users[username] = {
                'password': password,
                'is_admin': False # New users are not admins by default
            }
            save_users(users)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
            
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('is_admin', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/policies')
def policies():
    if 'username' not in session:
        flash('Please log in to view policies.', 'warning')
        return redirect(url_for('login'))

    policies_data = load_policies()
    acknowledgements = load_acknowledgements()
    user_acknowledgements = acknowledgements.get(session['username'], {})

    for policy_id, policy in policies_data.items():
        policy['acknowledged'] = policy_id in user_acknowledgements
        policy['acknowledgement_date'] = user_acknowledgements.get(policy_id, {}).get('timestamp')

    return render_template('policies.html', policies=policies_data.values())

@app.route('/acknowledge/<policy_id>', methods=['GET', 'POST'])
def acknowledge_policy(policy_id):
    if 'username' not in session:
        flash('Please log in to acknowledge policies.', 'warning')
        return redirect(url_for('login'))

    policies_data = load_policies()
    policy = policies_data.get(policy_id)

    if not policy:
        flash('Policy not found.', 'danger')
        return redirect(url_for('policies'))

    if request.method == 'POST':
        user_acknowledgements = load_acknowledgements()
        if session['username'] not in user_acknowledgements:
            user_acknowledgements[session['username']] = {}

        user_acknowledgements[session['username']][policy_id] = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        save_acknowledgements(user_acknowledgements)
        flash(f'Successfully acknowledged policy: {policy["title"]}', 'success')
        return redirect(url_for('policies'))

    return render_template('acknowledge_policy.html', policy=policy)

@app.route('/admin')
def admin():
    if 'username' not in session or not session.get('is_admin'):
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))

    policies_data = load_policies()
    users_data = load_users()
    acknowledgements_data = load_acknowledgements()

    # Prepare data for admin view
    compliance_data = []
    for user_id, user_info in users_data.items():
        user_compliance = {
            'username': user_id,
            'is_admin': user_info.get('is_admin', False),
            'acknowledged_policies': [],
            'pending_policies': []
        }
        user_acknowledgements = acknowledgements_data.get(user_id, {})

        for policy_id, policy_info in policies_data.items():
            if policy_id in user_acknowledgements:
                user_compliance['acknowledged_policies'].append({
                    'title': policy_info['title'],
                    'timestamp': user_acknowledgements[policy_id]['timestamp']
                })
            else:
                user_compliance['pending_policies'].append(policy_info['title'])
        compliance_data.append(user_compliance)

    return render_template('admin.html', policies=policies_data.values(), compliance_data=compliance_data)

@app.route('/admin/add_policy', methods=['POST'])
def admin_add_policy():
    if 'username' not in session or not session.get('is_admin'):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))

    title = request.form['title']
    content = request.form['content']

    if not title or not content:
        flash('Policy title and content are required.', 'danger')
        return redirect(url_for('admin'))

    policies_data = load_policies()
    new_policy_id = str(len(policies_data) + 1) # Simple ID generation
    policies_data[new_policy_id] = {'id': new_policy_id, 'title': title, 'content': content}
    save_policies(policies_data)
    flash('Policy added successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/delete_policy/<policy_id>', methods=['POST'])
def admin_delete_policy(policy_id):
    if 'username' not in session or not session.get('is_admin'):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))

    policies_data = load_policies()
    if policy_id in policies_data:
        del policies_data[policy_id]
        save_policies(policies_data)

        # Also remove acknowledgements for this policy
        acknowledgements = load_acknowledgements()
        for user_ack in acknowledgements.values():
            if policy_id in user_ack:
                del user_ack[policy_id]
        save_acknowledgements(acknowledgements)

        flash('Policy deleted successfully!', 'success')
    else:
        flash('Policy not found.', 'danger')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)
