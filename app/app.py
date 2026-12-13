from flask import Flask, jsonify, request, render_template_string
import os
import socket

app = Flask(__name__)

PATIENTS = [
    {"id": 101, "name": "Ramesh Sharma", "age": 45, "department": "Cardiology", "doctor": "Dr. Mehta", "status": "Admitted"},
    {"id": 102, "name": "Anita Verma", "age": 32, "department": "Orthopedics", "doctor": "Dr. Nair", "status": "Discharged"},
    {"id": 103, "name": "Suresh Yadav", "age": 58, "department": "Neurology", "doctor": "Dr. Rao", "status": "OPD"},
    {"id": 104, "name": "Priya Singh", "age": 29, "department": "General Medicine", "doctor": "Dr. Kapoor", "status": "Admitted"}
]

HTML_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MedCore Healthcare Portal</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f4f8; color: #1e293b; }
    .navbar { background: linear-gradient(135deg, #0f4c81, #1d6fa5); color: white; padding: 18px 40px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 10px rgba(0,0,0,0.12); }
    .navbar h1 { font-size: 22px; font-weight: 600; }
    .pod-tag { background: rgba(255,255,255,0.18); padding: 6px 14px; border-radius: 20px; font-size: 13px; }
    .container { max-width: 1100px; margin: 30px auto; padding: 0 20px; }
    .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-bottom: 28px; }
    .stat-card { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-left: 4px solid #0f4c81; }
    .stat-card h3 { font-size: 13px; color: #64748b; text-transform: uppercase; margin-bottom: 8px; }
    .stat-card p { font-size: 28px; font-weight: 700; color: #0f4c81; }
    .grid { display: grid; grid-template-columns: 320px 1fr; gap: 24px; }
    .panel { background: white; padding: 24px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    .panel h2 { font-size: 18px; margin-bottom: 16px; color: #0f4c81; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; }
    .form-group { margin-bottom: 14px; }
    .form-group label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 5px; color: #475569; }
    .form-group input, .form-group select { width: 100%; padding: 10px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }
    .btn { width: 100%; padding: 11px; background: #0f4c81; color: white; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
    .btn:hover { background: #0a365c; }
    .toolbar { display: flex; gap: 12px; margin-bottom: 16px; }
    .toolbar input { flex: 1; padding: 10px 14px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { padding: 13px 12px; text-align: left; border-bottom: 1px solid #e2e8f0; font-size: 14px; }
    th { background: #f8fafc; color: #475569; font-weight: 600; }
    .badge { padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; }
    .Admitted { background: #fef3c7; color: #92400e; }
    .OPD { background: #e0f2fe; color: #075985; }
    .Discharged { background: #dcfce7; color: #166534; }
    .del-btn { background: #fee2e2; color: #b91c1c; border: none; padding: 5px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; }
    .del-btn:hover { background: #fecaca; }
  </style>
</head>
<body>
  <div class="navbar">
    <h1>MedCore Healthcare — Patient Management</h1>
    <div class="pod-tag">GKE Pod: {{ pod_name }} | v5 GitOps CI/CD Live</div>
  </div>
  <div class="container">
    <div class="stats">
      <div class="stat-card"><h3>Total Patients</h3><p>{{ patients|length }}</p></div>
      <div class="stat-card"><h3>Admitted</h3><p>{{ patients|selectattr('status', 'equalto', 'Admitted')|list|length }}</p></div>
      <div class="stat-card"><h3>OPD Visits</h3><p>{{ patients|selectattr('status', 'equalto', 'OPD')|list|length }}</p></div>
      <div class="stat-card"><h3>Discharged</h3><p>{{ patients|selectattr('status', 'equalto', 'Discharged')|list|length }}</p></div>
    </div>
    <div class="grid">
      <div class="panel">
        <h2>Register New Patient</h2>
        <form id="patientForm">
          <div class="form-group"><label>Patient Name</label><input type="text" id="name" placeholder="e.g. Vikram Malhotra" required /></div>
          <div class="form-group"><label>Age</label><input type="number" id="age" placeholder="e.g. 42" min="1" max="120" required /></div>
          <div class="form-group"><label>Department</label>
            <select id="department"><option>Cardiology</option><option>Orthopedics</option><option>Neurology</option><option>General Medicine</option></select>
          </div>
          <div class="form-group"><label>Assigned Doctor</label><input type="text" id="doctor" placeholder="e.g. Dr. Sharma" required /></div>
          <div class="form-group"><label>Status</label>
            <select id="status"><option>Admitted</option><option>OPD</option><option>Discharged</option></select>
          </div>
          <button type="submit" class="btn">+ Add Patient Record</button>
        </form>
      </div>
      <div class="panel">
        <h2>Patient Directory</h2>
        <div class="toolbar"><input type="text" id="searchInput" onkeyup="filterTable()" placeholder="Search by name, department, or doctor..." /></div>
        <table>
          <thead><tr><th>ID</th><th>Name</th><th>Age</th><th>Department</th><th>Doctor</th><th>Status</th><th>Action</th></tr></thead>
          <tbody id="tableBody">
            {% for p in patients %}
            <tr>
              <td>#{{ p.id }}</td><td><strong>{{ p.name }}</strong></td><td>{{ p.age }}</td><td>{{ p.department }}</td><td>{{ p.doctor }}</td>
              <td><span class="badge {{ p.status }}">{{ p.status }}</span></td>
              <td><button class="del-btn" onclick="deletePatient({{ p.id }})">Remove</button></td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <script>
    document.getElementById('patientForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: document.getElementById('name').value,
        age: parseInt(document.getElementById('age').value),
        department: document.getElementById('department').value,
        doctor: document.getElementById('doctor').value,
        status: document.getElementById('status').value
      };
      const res = await fetch('/patients', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      if (res.ok) location.reload();
    });
    async function deletePatient(id) {
      const res = await fetch(`/patients/${id}`, { method: 'DELETE' });
      if (res.ok) location.reload();
    }
    function filterTable() {
      const q = document.getElementById('searchInput').value.toLowerCase();
      document.querySelectorAll('#tableBody tr').forEach(row => { row.style.display = row.innerText.toLowerCase().includes(q) ? '' : 'none'; });
    }
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_UI, patients=PATIENTS, pod_name=socket.gethostname())

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "patient-service", "pod": socket.gethostname()}), 200

@app.route("/patients", methods=["GET", "POST"])
def patients():
    if request.method == "POST":
        data = request.get_json()
        new_id = max([p["id"] for p in PATIENTS], default=100) + 1
        patient = {"id": new_id, "name": data.get("name"), "age": data.get("age"), "department": data.get("department"), "doctor": data.get("doctor"), "status": data.get("status", "OPD")}
        PATIENTS.append(patient)
        return jsonify(patient), 201
    return jsonify(PATIENTS), 200

@app.route("/patients/<int:patient_id>", methods=["DELETE"])
def delete_patient(patient_id):
    global PATIENTS
    PATIENTS = [p for p in PATIENTS if p["id"] != patient_id]
    return jsonify({"deleted": patient_id}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
EOFcd ~/gcp-healthcare-gitops/app

cat << 'EOF' > app.py
from flask import Flask, jsonify, request, render_template_string
import os
import socket

app = Flask(__name__)

PATIENTS = [
    {"id": 101, "name": "Ramesh Sharma", "age": 45, "department": "Cardiology", "doctor": "Dr. Mehta", "status": "Admitted"},
    {"id": 102, "name": "Anita Verma", "age": 32, "department": "Orthopedics", "doctor": "Dr. Nair", "status": "Discharged"},
    {"id": 103, "name": "Suresh Yadav", "age": 58, "department": "Neurology", "doctor": "Dr. Rao", "status": "OPD"},
    {"id": 104, "name": "Priya Singh", "age": 29, "department": "General Medicine", "doctor": "Dr. Kapoor", "status": "Admitted"}
]

HTML_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MedCore Healthcare Portal</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f4f8; color: #1e293b; }
    .navbar { background: linear-gradient(135deg, #0f4c81, #1d6fa5); color: white; padding: 18px 40px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 10px rgba(0,0,0,0.12); }
    .navbar h1 { font-size: 22px; font-weight: 600; }
    .pod-tag { background: rgba(255,255,255,0.18); padding: 6px 14px; border-radius: 20px; font-size: 13px; }
    .container { max-width: 1100px; margin: 30px auto; padding: 0 20px; }
    .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-bottom: 28px; }
    .stat-card { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-left: 4px solid #0f4c81; }
    .stat-card h3 { font-size: 13px; color: #64748b; text-transform: uppercase; margin-bottom: 8px; }
    .stat-card p { font-size: 28px; font-weight: 700; color: #0f4c81; }
    .grid { display: grid; grid-template-columns: 320px 1fr; gap: 24px; }
    .panel { background: white; padding: 24px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    .panel h2 { font-size: 18px; margin-bottom: 16px; color: #0f4c81; border-bottom: 1px solid #e2e8f0; padding-bottom: 10px; }
    .form-group { margin-bottom: 14px; }
    .form-group label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 5px; color: #475569; }
    .form-group input, .form-group select { width: 100%; padding: 10px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }
    .btn { width: 100%; padding: 11px; background: #0f4c81; color: white; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
    .btn:hover { background: #0a365c; }
    .toolbar { display: flex; gap: 12px; margin-bottom: 16px; }
    .toolbar input { flex: 1; padding: 10px 14px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 14px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { padding: 13px 12px; text-align: left; border-bottom: 1px solid #e2e8f0; font-size: 14px; }
    th { background: #f8fafc; color: #475569; font-weight: 600; }
    .badge { padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; }
    .Admitted { background: #fef3c7; color: #92400e; }
    .OPD { background: #e0f2fe; color: #075985; }
    .Discharged { background: #dcfce7; color: #166534; }
    .del-btn { background: #fee2e2; color: #b91c1c; border: none; padding: 5px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; }
    .del-btn:hover { background: #fecaca; }
  </style>
</head>
<body>
  <div class="navbar">
    <h1>MedCore Healthcare — Patient Management</h1>
    <div class="pod-tag">GKE Pod: {{ pod_name }} | v5 GitOps CI/CD Live</div>
  </div>
  <div class="container">
    <div class="stats">
      <div class="stat-card"><h3>Total Patients</h3><p>{{ patients|length }}</p></div>
      <div class="stat-card"><h3>Admitted</h3><p>{{ patients|selectattr('status', 'equalto', 'Admitted')|list|length }}</p></div>
      <div class="stat-card"><h3>OPD Visits</h3><p>{{ patients|selectattr('status', 'equalto', 'OPD')|list|length }}</p></div>
      <div class="stat-card"><h3>Discharged</h3><p>{{ patients|selectattr('status', 'equalto', 'Discharged')|list|length }}</p></div>
    </div>
    <div class="grid">
      <div class="panel">
        <h2>Register New Patient</h2>
        <form id="patientForm">
          <div class="form-group"><label>Patient Name</label><input type="text" id="name" placeholder="e.g. Vikram Malhotra" required /></div>
          <div class="form-group"><label>Age</label><input type="number" id="age" placeholder="e.g. 42" min="1" max="120" required /></div>
          <div class="form-group"><label>Department</label>
            <select id="department"><option>Cardiology</option><option>Orthopedics</option><option>Neurology</option><option>General Medicine</option></select>
          </div>
          <div class="form-group"><label>Assigned Doctor</label><input type="text" id="doctor" placeholder="e.g. Dr. Sharma" required /></div>
          <div class="form-group"><label>Status</label>
            <select id="status"><option>Admitted</option><option>OPD</option><option>Discharged</option></select>
          </div>
          <button type="submit" class="btn">+ Add Patient Record</button>
        </form>
      </div>
      <div class="panel">
        <h2>Patient Directory</h2>
        <div class="toolbar"><input type="text" id="searchInput" onkeyup="filterTable()" placeholder="Search by name, department, or doctor..." /></div>
        <table>
          <thead><tr><th>ID</th><th>Name</th><th>Age</th><th>Department</th><th>Doctor</th><th>Status</th><th>Action</th></tr></thead>
          <tbody id="tableBody">
            {% for p in patients %}
            <tr>
              <td>#{{ p.id }}</td><td><strong>{{ p.name }}</strong></td><td>{{ p.age }}</td><td>{{ p.department }}</td><td>{{ p.doctor }}</td>
              <td><span class="badge {{ p.status }}">{{ p.status }}</span></td>
              <td><button class="del-btn" onclick="deletePatient({{ p.id }})">Remove</button></td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <script>
    document.getElementById('patientForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        name: document.getElementById('name').value,
        age: parseInt(document.getElementById('age').value),
        department: document.getElementById('department').value,
        doctor: document.getElementById('doctor').value,
        status: document.getElementById('status').value
      };
      const res = await fetch('/patients', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      if (res.ok) location.reload();
    });
    async function deletePatient(id) {
      const res = await fetch(`/patients/${id}`, { method: 'DELETE' });
      if (res.ok) location.reload();
    }
    function filterTable() {
      const q = document.getElementById('searchInput').value.toLowerCase();
      document.querySelectorAll('#tableBody tr').forEach(row => { row.style.display = row.innerText.toLowerCase().includes(q) ? '' : 'none'; });
    }
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_UI, patients=PATIENTS, pod_name=socket.gethostname())

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "patient-service", "pod": socket.gethostname()}), 200

@app.route("/patients", methods=["GET", "POST"])
def patients():
    if request.method == "POST":
        data = request.get_json()
        new_id = max([p["id"] for p in PATIENTS], default=100) + 1
        patient = {"id": new_id, "name": data.get("name"), "age": data.get("age"), "department": data.get("department"), "doctor": data.get("doctor"), "status": data.get("status", "OPD")}
        PATIENTS.append(patient)
        return jsonify(patient), 201
    return jsonify(PATIENTS), 200

@app.route("/patients/<int:patient_id>", methods=["DELETE"])
def delete_patient(patient_id):
    global PATIENTS
    PATIENTS = [p for p in PATIENTS if p["id"] != patient_id]
    return jsonify({"deleted": patient_id}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
