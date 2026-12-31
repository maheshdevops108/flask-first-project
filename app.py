import os
from flask import Flask, request, jsonify
from pymongo import MongoClient

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
db = client["student_db"]
students_collection = db["students"]

@app.route("/")
def home():
    students = list(students_collection.find({}, {"_id": 0}))
    return jsonify({
        "service": "Student Registration System",
        "count": len(students),
        "students": students
    }), 200

@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()
    if not data or "name" not in data or "roll_no" not in data:
        return jsonify({"error": "Missing name or roll_no"}), 400
    students_collection.insert_one({
        "name": data["name"],
        "roll_no": data["roll_no"]
    })
    return jsonify({"message": "Student added successfully"}), 201

@app.route("/health")
def health():
    try:
        client.admin.command("ping")
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
