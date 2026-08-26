from flask import Blueprint, jsonify, request
from app.models.target import Target
from app.models.ping import PingLog

api_bp = Blueprint('api', __name__)

@api_bp.route('/targets', methods=['GET', 'POST'])
def targets():
    if request.method == 'POST':
        data = request.get_json() or {}
        url = data.get('url', '').strip()
        name = data.get('name', '').strip() or 'Unnamed'
        if not url:
            return jsonify({'error': 'URL required'}), 400
        tid = Target.create(url, name)
        return jsonify({'id': tid, 'status': 'created'}), 201
    return jsonify(Target.get_all())

@api_bp.route('/targets/<tid>', methods=['DELETE'])
def del_target(tid):
    Target.delete(tid)
    return jsonify({'status': 'deleted'})

@api_bp.route('/stats', methods=['GET'])
def stats():
    logs = PingLog.get_recent(50)
    return jsonify({'logs': logs})
