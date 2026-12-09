from flask import Blueprint, request

trainees_bp = Blueprint('trainees', __name__)


@trainees_bp.route('', methods=['GET'])
def list_trainees():
    return {'trainees': []}, 200


@trainees_bp.route('', methods=['POST'])
def create_trainee():
    data = request.get_json(silent=True)
    print(data)
    return {'received': data}, 200
