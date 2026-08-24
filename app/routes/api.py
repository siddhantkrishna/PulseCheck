from flask import Blueprint, jsonify, request
from app.models.target import Target
from app.models.ping import PingLog
api_bp = Blueprint('api', __name__)
@api_bp.route('/targets', methods=['GET', 'POST'])
def targets():
    if request.method == 'POST':
        data = request.json
        Target.create(data['url'], data.get('name', 'Unknown'))
        return jsonify({'status': 'added'})
    return jsonify(Target.get_all())
@api_bp.route('/targets/<tid>', methods=['DELETE'])
def del_target(tid):
    Target.delete(tid)
    return jsonify({'status': 'deleted'})
@api_bp.route('/stats', methods=['GET'])
def stats():
    return jsonify({'logs': PingLog.get_recent(100)})
# API v1 routes finalized
