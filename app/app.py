from flask import Flask, jsonify, render_template_string
import os

app = Flask(__name__)

PATIENTS = [
    {"id": 101, "name": "Ramesh Sharma", "department": "Cardiology", "status": "Admitted"},
    {"id": 102, "name": "Anita Verma", "department": "Orthopedics", "status": "Discharged"},
    {"id": 103, "name": "Suresh Yadav", "department": "Neurology", "status": "OPD"}
]

HTML_UI = """
<!DOCTYPE html>
<html>
<head>
  <title>Healthcare Patient Portal</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 40px; }
    .card { max-width: 700px; margin: auto; background: white; padding: 24px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
    h2 { color: #0f4c81; margin-top: 0; }
    table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    th, td { padding: 12px; border-bottom: 1px solid #e2e8f0; text-align: left; }
    th { background: #0f4c81; color: white; }
    .badge { padding: 4px 10px; border-radius: 12px; font-size: 12px; background: #e6f4ea; color: #137333; }
  </style>
</head>
<body>
  <div class="card">
    <h2>Healthcare Management Platform — Patient Service</h2>
    <p>Running on <b>GKE</b> | Deployed via <b>Helm &amp; ArgoCD</b></p>
    <table>
      <tr><th>ID</th><th>Patient Name</th><th>Department</th><th>Status</th></tr>
      {% for p in patients %}
      <tr>
        <td>{{ p.id }}</td>
        <td>{{ p.name }}</td>
        <td>{{ p.department }}</td>
        <td><span class="badge">{{ p.status }}</span></td>
      </tr>
      {% endfor %}
    </table>
  </div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_UI, patients=PATIENTS)

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "patient-service"}), 200

@app.route("/patients")
def patients():
    return jsonify(PATIENTS), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
