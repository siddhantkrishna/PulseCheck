from flask import Blueprint, jsonify, request
from app.models.target import Target
from app.models.ping import PingLog
api_bp = Blueprint('api', __name__)
