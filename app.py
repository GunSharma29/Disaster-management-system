from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import Database
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'

# Initialize database
db = Database()
db.connect()

# ==================== AUTHENTICATION ====================

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_type = request.form.get('user_type')
        if user_type == 'victim':
            query = "SELECT * FROM victims WHERE username = %s AND password = %s"
            victim = db.fetch_one(query, (username, password))
            
            if victim:
                session['victim_id'] = victim['victim_id']
                session['username'] = victim['username']
                session['user_type'] = 'victim'
                session['full_name'] = victim['name']
                
                flash(f'Welcome {victim["name"]}!', 'success')
                return redirect(url_for('victim_dashboard'))
            else:
                flash('Invalid credentials! Please try again.', 'error')
        else:
        
        # Validate user
            query = "SELECT * FROM users WHERE username = %s AND password = %s AND user_type = %s"
            user = db.fetch_one(query, (username, password, user_type))
        
            if user:
                session['user_id'] = user['user_id']
                session['username'] = user['username']
                session['user_type'] = user['user_type']
                session['full_name'] = user['full_name']
            
                flash(f'Welcome {user["full_name"]}!', 'success')
            
            # Redirect based on user type
                if user_type == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user_type == 'donor':
                    return redirect(url_for('donor_dashboard'))
                elif user_type == 'volunteer':
                    return redirect(url_for('volunteer_dashboard'))
                elif user_type == 'rescue_team':
                    return redirect(url_for('rescue_dashboard'))
            else:
                flash('Invalid credentials! Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        phone = request.form.get('phone')
        full_name = request.form.get('full_name')
        user_type = request.form.get('user_type')
        address = request.form.get('address')
        
        # Handle VICTIM registration separately (different table)
        if user_type == 'victim':
            # Check if victim username already exists
            check_query = "SELECT * FROM victims WHERE username = %s"
            existing = db.fetch_one(check_query, (username,))
            
            if existing:
                flash('Username already exists!', 'error')
            else:
                # Insert new victim into victims table
                insert_query = """
                    INSERT INTO victims (username, password, name, contact, address, status, injury_status)
                    VALUES (%s, %s, %s, %s, %s, 'Safe', 'None')
                """
                victim_id = db.execute_query(insert_query, (username, password, full_name, phone, address))
                
                if victim_id:
                    flash('Registration successful! Please login as Victim.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Registration failed. Please try again.', 'error')
        
        # Handle OTHER user types (admin, donor, volunteer, rescue_team)
        else:
        
        # Check if user already exists
            check_query = "SELECT * FROM users WHERE username = %s OR email = %s"
            existing = db.fetch_one(check_query, (username, email))
        
            if existing:
                flash('Username or email already exists!', 'error')
            else:
            # Insert new user
                insert_query = """
                    INSERT INTO users (username, password, email, phone, user_type, full_name, address) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                user_id = db.execute_query(insert_query, (username, password, email, phone, user_type, full_name, address))
            
                if user_id:
                # Create additional records based on user type
                    if user_type == 'volunteer':
                        db.execute_query("INSERT INTO volunteers (user_id) VALUES (%s)", (user_id,))
                    elif user_type == 'rescue_team':
                        db.execute_query("INSERT INTO rescue_teams (user_id, team_name) VALUES (%s, %s)", (user_id, full_name))
                
                    flash('Registration successful! Please login.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Registration failed. Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

# ==================== ADMIN DASHBOARD ====================

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['user_type'] != 'admin':
        flash('Unauthorized access!', 'error')
        return redirect(url_for('login'))
    
    # Fetch statistics
    stats = {
        'total_disasters': db.fetch_one("SELECT COUNT(*) as count FROM disasters")['count'],
        'active_disasters': db.fetch_one("SELECT COUNT(*) as count FROM disasters WHERE status='Active'")['count'],
        'total_victims': db.fetch_one("SELECT COUNT(*) as count FROM victims")['count'],
        'total_volunteers': db.fetch_one("SELECT COUNT(*) as count FROM volunteers")['count'],
        'total_donations': db.fetch_one("SELECT COALESCE(SUM(amount), 0) as total FROM donations")['total'],
        'total_resources': db.fetch_one("SELECT COUNT(*) as count FROM resources")['count']
    }
    
    # Fetch recent disasters
    disasters = db.fetch_query("SELECT * FROM disasters ORDER BY date_occurred DESC LIMIT 5")
    
    # Fetch recent donations
    donations = db.fetch_query("""
        SELECT d.*, u.full_name as donor_name 
        FROM donations d 
        LEFT JOIN users u ON d.donor_id = u.user_id 
        ORDER BY donation_date DESC LIMIT 5
    """)
    
    return render_template('admin_dashboard.html', stats=stats, disasters=disasters, donations=donations)

@app.route('/admin/disasters')
def admin_disasters():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    disasters = db.fetch_query("SELECT * FROM disasters ORDER BY date_occurred DESC")
    return render_template('admin_disasters.html', disasters=disasters)

@app.route('/admin/add_disaster', methods=['POST'])
def add_disaster():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    data = request.form
    query = """
        INSERT INTO disasters (disaster_name, disaster_type, location, severity, date_occurred, description, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    disaster_id = db.execute_query(query, (
        data['disaster_name'], data['disaster_type'], data['location'], 
        data['severity'], data['date_occurred'], data['description'], data['status']
    ))
    
    if disaster_id:
        flash('Disaster added successfully!', 'success')
    else:
        flash('Failed to add disaster', 'error')
    
    return redirect(url_for('admin_disasters'))

@app.route('/admin/victims')
def admin_victims():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    victims = db.fetch_query("""
        SELECT v.*, d.disaster_name 
        FROM victims v 
        LEFT JOIN disasters d ON v.disaster_id = d.disaster_id
        ORDER BY v.registered_at DESC
    """)
    disasters = db.fetch_query("SELECT disaster_id, disaster_name FROM disasters WHERE status='Active'")
    return render_template('admin_victims.html', victims=victims, disasters=disasters)

@app.route('/admin/resources')
def admin_resources():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    resources = db.fetch_query("SELECT * FROM resources ORDER BY created_at DESC")
    return render_template('admin_resources.html', resources=resources)

@app.route('/admin/add_resource', methods=['POST'])
def add_resource():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    data = request.form
    query = """
        INSERT INTO resources (resource_name, resource_type, quantity, unit, location, status, added_by)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    resource_id = db.execute_query(query, (
        data['resource_name'], data['resource_type'], data['quantity'],
        data['unit'], data['location'], data['status'], session['user_id']
    ))
    if resource_id:
    
        flash('Resource added successfully!', 'success')
    else:
        flash('Failed to add resource', 'error')
            
    return redirect(url_for('admin_resources'))

# ==================== DONOR DASHBOARD ====================

@app.route('/donor/dashboard')
def donor_dashboard():
    if 'user_id' not in session or session['user_type'] != 'donor':
        return redirect(url_for('login'))
    
    # Fetch donor's donations
    donations = db.fetch_query("""
        SELECT d.*, dis.disaster_name 
        FROM donations d 
        LEFT JOIN disasters dis ON d.disaster_id = dis.disaster_id
        WHERE d.donor_id = %s 
        ORDER BY d.donation_date DESC
    """, (session['user_id'],))
    
    # Fetch active disasters
    disasters = db.fetch_query("SELECT * FROM disasters WHERE status='Active'")
    
    # Calculate total donations
    total = db.fetch_one("""
        SELECT COALESCE(SUM(amount), 0) as total 
        FROM donations 
        WHERE donor_id = %s
    """, (session['user_id'],))
    
    return render_template('donor_dashboard.html', donations=donations, disasters=disasters, total=total['total'])

@app.route('/donor/donate', methods=['POST'])
def make_donation():
    if 'user_id' not in session or session['user_type'] != 'donor':
        return jsonify({'success': False})
    
    data = request.form
    query = """
        INSERT INTO donations (donor_id, disaster_id, donation_type, amount, description, status)
        VALUES (%s, %s, %s, %s, %s, 'Received')
    """
    db.execute_query(query, (
        session['user_id'], data['disaster_id'], data['donation_type'],
        data.get('amount', 0), data['description']
    ))
    
    flash('Thank you for your generous donation!', 'success')
    return redirect(url_for('donor_dashboard'))

# ==================== VOLUNTEER DASHBOARD ====================

@app.route('/volunteer/dashboard')
def volunteer_dashboard():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return redirect(url_for('login'))
    
    # Fetch volunteer info
    volunteer = db.fetch_one("""
        SELECT v.*, d.disaster_name, d.location 
        FROM volunteers v 
        LEFT JOIN disasters d ON v.assigned_disaster = d.disaster_id
        WHERE v.user_id = %s
    """, (session['user_id'],))
    
    # Fetch active disasters
    disasters = db.fetch_query("SELECT * FROM disasters WHERE status='Active'")
    
    return render_template('volunteer_dashboard.html', volunteer=volunteer, disasters=disasters)

@app.route('/volunteer/update_availability', methods=['POST'])
def update_availability():
    if 'user_id' not in session or session['user_type'] != 'volunteer':
        return jsonify({'success': False})
    
    availability = request.form.get('availability')
    skills = request.form.get('skills', '')
    db.execute_query("UPDATE volunteers SET availability = %s WHERE user_id = %s", 
                     (availability,skills, session['user_id']))
    
    flash('Availability updated successfully!', 'success')
    return redirect(url_for('volunteer_dashboard'))

# ==================== RESCUE TEAM DASHBOARD ====================

@app.route('/rescue/dashboard')
def rescue_dashboard():
    if 'user_id' not in session or session['user_type'] != 'rescue_team':
        return redirect(url_for('login'))
    
    # Fetch rescue team info
    team = db.fetch_one("""
        SELECT r.*, d.disaster_name, d.location, d.severity 
        FROM rescue_teams r 
        LEFT JOIN disasters d ON r.assigned_disaster = d.disaster_id
        WHERE r.user_id = %s
    """, (session['user_id'],))
    
    # Fetch victims needing rescue
    victims = db.fetch_query("""
        SELECT v.*, d.disaster_name 
        FROM victims v 
        LEFT JOIN disasters d ON v.disaster_id = d.disaster_id
        WHERE v.status IN ('Missing', 'Rescued') AND v.injury_status IN ('Severe', 'Critical')
        ORDER BY v.injury_status DESC
    """)
    
    return render_template('rescue_dashboard.html', team=team, victims=victims)

@app.route('/rescue/update_status', methods=['POST'])
def update_rescue_status():
    if 'user_id' not in session or session['user_type'] != 'rescue_team':
        return jsonify({'success': False})
    
    status = request.form.get('status')
    specialization = request.form.get('specialization', '')
    equipment = request.form.get('equipment', '')
    members_count = request.form.get('members_count', 1)
    db.execute_query("UPDATE rescue_teams SET status = %s WHERE user_id = %s", 
                     (status,specialization, equipment, members_count, session['user_id']))
    
    flash('Status updated successfully!', 'success')
    return redirect(url_for('rescue_dashboard'))

# ==================== ADMIN VOLUNTEERS ====================

@app.route('/admin/volunteers')
def admin_volunteers():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    # Fetch statistics
    stats = {
        'total_volunteers': db.fetch_one("SELECT COUNT(*) as count FROM volunteers")['count'],
        'available_volunteers': db.fetch_one("SELECT COUNT(*) as count FROM volunteers WHERE availability='Available'")['count'],
        'busy_volunteers': db.fetch_one("SELECT COUNT(*) as count FROM volunteers WHERE availability='Busy'")['count'],
        'unavailable_volunteers': db.fetch_one("SELECT COUNT(*) as count FROM volunteers WHERE availability='Unavailable'")['count']
    }
    
    # Fetch all volunteers with user details
    volunteers = db.fetch_query("""
        SELECT v.*, u.full_name, u.email, u.phone, d.disaster_name
        FROM volunteers v
        JOIN users u ON v.user_id = u.user_id
        LEFT JOIN disasters d ON v.assigned_disaster = d.disaster_id
        ORDER BY v.volunteer_id DESC
    """)
    
    # Fetch active disasters for assignment
    disasters = db.fetch_query("SELECT disaster_id, disaster_name, location FROM disasters WHERE status='Active'")
    
    return render_template('admin_volunteers.html', volunteers=volunteers, stats=stats, disasters=disasters)

@app.route('/admin/assign_volunteer', methods=['POST'])
def assign_volunteer():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    volunteer_id = request.form.get('volunteer_id')
    disaster_id = request.form.get('disaster_id')
    
    db.execute_query(
        "UPDATE volunteers SET assigned_disaster = %s, availability = 'Busy' WHERE volunteer_id = %s",
        (disaster_id, volunteer_id)
    )
    
    flash('Volunteer assigned successfully!', 'success')
    return redirect(url_for('admin_volunteers'))

# ==================== ADMIN DONATIONS ====================

@app.route('/admin/donations')
def admin_donations():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    type_filter = request.args.get('donation_type', '')
    
    # Build query with filters
    query = """
        SELECT d.*, u.full_name as donor_name, dis.disaster_name
        FROM donations d
        LEFT JOIN users u ON d.donor_id = u.user_id
        LEFT JOIN disasters dis ON d.disaster_id = dis.disaster_id
        WHERE 1=1
    """
    params = []
    
    if status_filter:
        query += " AND d.status = %s"
        params.append(status_filter)
    
    if type_filter:
        query += " AND d.donation_type = %s"
        params.append(type_filter)
    
    query += " ORDER BY d.donation_date DESC"
    
    donations = db.fetch_query(query, tuple(params) if params else None)
    
    # Calculate statistics
    stats = {
        'total_amount': db.fetch_one("SELECT COALESCE(SUM(amount), 0) as total FROM donations WHERE donation_type='Money'")['total'],
        'total_donations': db.fetch_one("SELECT COUNT(*) as count FROM donations")['count'],
        'pending_donations': db.fetch_one("SELECT COUNT(*) as count FROM donations WHERE status='Pending'")['count'],
        'utilized_donations': db.fetch_one("SELECT COUNT(*) as count FROM donations WHERE status='Utilized'")['count']
    }
    
    # Get donations by type
    donation_types = db.fetch_query("""
        SELECT 
            donation_type,
            COUNT(*) as count,
            SUM(amount) as total_amount
        FROM donations
        GROUP BY donation_type
        ORDER BY count DESC
    """)
    
    return render_template('admin_donations.html', donations=donations, stats=stats, donation_types=donation_types)

@app.route('/admin/update_donation_status', methods=['POST'])
def update_donation_status():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    donation_id = request.form.get('donation_id')
    status = request.form.get('status')
    
    db.execute_query(
        "UPDATE donations SET status = %s WHERE donation_id = %s",
        (status, donation_id)
    )
    
    flash(f'Donation status updated to {status}!', 'success')
    return redirect(url_for('admin_donations'))

@app.route('/admin/rescue_teams')
def admin_rescue_teams():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    teams = db.fetch_query("""
        SELECT r.*, u.full_name, u.email, u.phone, d.disaster_name
        FROM rescue_teams r
        JOIN users u ON r.user_id = u.user_id
        LEFT JOIN disasters d ON r.assigned_disaster = d.disaster_id
        ORDER BY r.team_id DESC
    """)
    
    disasters = db.fetch_query("SELECT disaster_id, disaster_name, location FROM disasters WHERE status='Active'")
    
    return render_template('admin_rescue_teams.html', teams=teams, disasters=disasters)


# ==================== ADMIN USERS MANAGEMENT ====================

@app.route('/admin/users')
def admin_users():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    # Get filter parameter
    user_type_filter = request.args.get('user_type', '')
    
    # Build query with filter
    query = "SELECT * FROM users WHERE 1=1"
    params = []
    
    if user_type_filter:
        query += " AND user_type = %s"
        params.append(user_type_filter)
    
    query += " ORDER BY created_at DESC"
    
    users = db.fetch_query(query, tuple(params) if params else None)
    
    # Calculate statistics
    stats = {
        'total_users': db.fetch_one("SELECT COUNT(*) as count FROM users")['count'],
        'admin_users': db.fetch_one("SELECT COUNT(*) as count FROM users WHERE user_type='admin'")['count'],
        'donor_users': db.fetch_one("SELECT COUNT(*) as count FROM users WHERE user_type='donor'")['count'],
        'volunteer_users': db.fetch_one("SELECT COUNT(*) as count FROM users WHERE user_type='volunteer'")['count'],
        'rescue_users': db.fetch_one("SELECT COUNT(*) as count FROM users WHERE user_type='rescue_team'")['count']
    }
    
    # Get donor details with donation summary
    donors = db.fetch_query("""
        SELECT 
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            COUNT(d.donation_id) as total_donations,
            SUM(d.amount) as total_amount
        FROM users u
        LEFT JOIN donations d ON u.user_id = d.donor_id
        WHERE u.user_type = 'donor'
        GROUP BY u.user_id
        ORDER BY total_amount DESC
    """)
    
    return render_template('admin_users.html', users=users, stats=stats, donors=donors)


@app.route('/admin/add_victim', methods=['POST'])
def add_victim():
    if 'user_id' not in session or session['user_type'] != 'admin':
        return redirect(url_for('login'))
    
    data = request.form
    query = """
        INSERT INTO victims (disaster_id, name, age, gender, contact, address, injury_status, medical_needs, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    victim_id = db.execute_query(query, (
        data['disaster_id'],
        data['name'],
        data.get('age'),
        data.get('gender'),
        data.get('contact'),
        data.get('address'),
        data.get('injury_status', 'None'),
        data.get('medical_needs', ''),
        data.get('status', 'Missing')
    ))
    
    if victim_id:
        flash('Victim registered successfully!', 'success')
    else:
        flash('Failed to register victim', 'error')
    
    return redirect(url_for('admin_victims'))

# ==================== VICTIM DASHBOARD ====================

@app.route('/victim/dashboard')
def victim_dashboard():
    if 'victim_id' not in session or session['user_type'] != 'victim':
        return redirect(url_for('login'))
    
    # Fetch victim info
    victim = db.fetch_one("""
        SELECT * FROM victims WHERE victim_id = %s
    """, (session['victim_id'],))
    
    # Fetch related disaster info
    disaster = None
    if victim and victim['disaster_id']:
        disaster = db.fetch_one("""
            SELECT * FROM disasters WHERE disaster_id = %s
        """, (victim['disaster_id'],))
    
    return render_template('victim_dashboard.html', victim=victim, disaster=disaster)

@app.route('/victim/update_status', methods=['POST'])
def update_victim_status():
    if 'victim_id' not in session or session['user_type'] != 'victim':
        return redirect(url_for('login'))
    
    status = request.form.get('status')
    injury_status = request.form.get('injury_status')
    address = request.form.get('address')
    medical_needs = request.form.get('medical_needs')
    
    db.execute_query("""
        UPDATE victims 
        SET status = %s, injury_status = %s, address = %s, medical_needs = %s 
        WHERE victim_id = %s
    """, (status, injury_status, address, medical_needs, session['victim_id']))
    
    flash('Status updated successfully!', 'success')
    return redirect(url_for('victim_dashboard'))

@app.route('/victim/request_help', methods=['POST'])
def request_help():
    if 'victim_id' not in session or session['user_type'] != 'victim':
        return redirect(url_for('login'))
    
    # For now, just update victim status to show they need help
    help_type = request.form.get('help_type')
    urgency = request.form.get('urgency')
    details = request.form.get('details')
    
    # Update medical needs with help request
    help_message = f"[{urgency}] {help_type}: {details}"
    
    db.execute_query("""
        UPDATE victims 
        SET medical_needs = %s, status = 'Missing'
        WHERE victim_id = %s
    """, (help_message, session['victim_id']))
    
    flash('Help request sent! Rescue teams have been notified.', 'success')
    return redirect(url_for('victim_dashboard'))


# ==================== RUN APPLICATION ====================

if __name__ == '__main__':
    app.run(debug=True, port=5000)
