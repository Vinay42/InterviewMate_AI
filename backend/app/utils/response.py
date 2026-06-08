from flask import jsonify


def success_response(data=None, message="Success", status=200):
    payload = {"success": True, "message": message, "data": data}
    return jsonify(payload), status


def error_response(message="Error", status=400):
    return jsonify({"success": False, "message": message}), status
