# app/routes.py
from flask import Blueprint, render_template, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
import os
from config import Config
import json

bp = Blueprint('main', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Process the EEG file
            from app.utils.eeg_processor import process_eeg
            from app.utils.dream_analyzer import analyze_dream
            
            # Process the EEG data
            print("Processing EEG...")
            eeg_data = process_eeg(filepath)
            print(f"EEG Data Status: {eeg_data.get('status')}")
            
            # Analyze the dream
            print("Analyzing dream...")
            analysis = analyze_dream(eeg_data)
            print(f"Analysis Status: {analysis.get('status')}")
            print("Analysis keys:", analysis.keys())
            
            # Debug output
            if 'dream_interpretation' in analysis:
                print("Dream interpretation found!")
                print("Narrative preview:", analysis['dream_interpretation']['narrative'][:200])
            else:
                print("NO dream_interpretation in analysis!")
            
            return jsonify({
                'status': 'success',
                'filename': filename,
                'analysis': analysis
            })
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'status': 'error',
                'message': f'Error processing file: {str(e)}'
            }), 500
    
    return jsonify({'error': 'File type not allowed'}), 400

@bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)