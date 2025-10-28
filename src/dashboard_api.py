# src/dashboard_api.py
from flask import Flask, jsonify, request
import asyncio
import json
from dashboard import security_dashboard, AlertSeverity

app = Flask(__name__)

@app.route('/api/dashboard/overview')
def get_dashboard_overview():
    """Get complete dashboard overview"""
    data = asyncio.run(security_dashboard.get_dashboard_data())
    return jsonify(data)

@app.route('/api/alerts')
def get_alerts():
    """Get filtered alerts"""
    severity = request.args.get('severity')
    component = request.args.get('component')
    acknowledged = request.args.get('acknowledged')
    
    acknowledged_bool = None
    if acknowledged:
        acknowledged_bool = acknowledged.lower() == 'true'
    
    alerts = asyncio.run(security_dashboard.get_alerts(
        severity=severity,
        component=component, 
        acknowledged=acknowledged_bool
    ))
    return jsonify(alerts)

@app.route('/api/alerts/<alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    """Acknowledge an alert"""
    data = request.get_json()
    user = data.get('user', 'unknown')
    notes = data.get('notes', '')
    
    asyncio.run(security_dashboard.acknowledge_alert(alert_id, user, notes))
    return jsonify({'status': 'success'})

@app.route('/api/alerts/<alert_id>/false-positive', methods=['POST'])
def mark_false_positive(alert_id):
    """Mark alert as false positive"""
    data = request.get_json()
    user = data.get('user', 'unknown')
    
    asyncio.run(security_dashboard.mark_false_positive(alert_id, user))
    return jsonify({'status': 'success'})

@app.route('/api/metrics')
def get_metrics():
    """Get security metrics"""
    metrics = asyncio.run(security_dashboard.get_metrics_summary())
    return jsonify(metrics)

@app.route('/api/report')
def generate_report():
    """Generate security report"""
    report = security_dashboard.generate_dashboard_report()
    return jsonify(report)

@app.route('/api/zero-trust/sessions')
def get_zero_trust_sessions():
    """Get Zero-Trust sessions"""
    data = asyncio.run(security_dashboard.get_dashboard_data())
    return jsonify(data['zero_trust_sessions'])

@app.route('/api/blockchain/transactions')
def get_blockchain_transactions():
    """Get blockchain transactions"""
    data = asyncio.run(security_dashboard.get_dashboard_data())
    return jsonify(data['blockchain_transactions'])

@app.route('/api/ai/model-status')
def get_ai_model_status():
    """Get AI model status"""
    data = asyncio.run(security_dashboard.get_dashboard_data())
    return jsonify(data['ai_model_status'])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)