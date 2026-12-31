from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "service": "flask-first-project",
        "message": "CI/CD Pipeline is live!"
    }), 200

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/items/<int:item_id>")
def get_item(item_id):
    items = {1: "Docker", 2: "Amazon ECR", 3: "Amazon EC2"}
    if item_id not in items:
        return jsonify({"error": "Item not found"}), 404
    return jsonify({"id": item_id, "name": items[item_id]}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
