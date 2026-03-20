#!/usr/bin/env python3
"""
政策文件分析系统 - Flask后端主程序
"""

import os
import uuid
import json
import traceback
from datetime import datetime
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename

app = Flask(__name__, template_folder='frontend', static_folder='frontend')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['EXPORT_FOLDER'] = 'exports'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)
os.makedirs('data', exist_ok=True)

from backend.extractor import TextExtractor
from backend.analyzer import PolicyAnalyzer
from backend.comparer import PolicyComparer
from backend.exporter import ReportExporter
from backend.risk_detector import RiskDetector
from backend.trend_analyzer import TrendAnalyzer

extractor = TextExtractor()
analyzer = PolicyAnalyzer()
comparer = PolicyComparer()
exporter = ReportExporter()
risk_detector = RiskDetector()
trend_analyzer = TrendAnalyzer()

stored_files = {}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' in request.files:
            file = request.files['file']
            if file.filename == '':
                return jsonify({'success': False, 'error': '未选择文件'})
            
            file_id = str(uuid.uuid4())
            filename = secure_filename(file.filename)
            ext = os.path.splitext(filename)[1].lower()
            
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}{ext}")
            file.save(filepath)
            
            text = extractor.extract(filepath)
            if text.startswith('[错误]'):
                os.remove(filepath)
                return jsonify({'success': False, 'error': text})
            
            stored_files[file_id] = {
                'id': file_id,
                'filename': filename,
                'filepath': filepath,
                'text': text,
                'type': ext,
                'size': os.path.getsize(filepath),
                'upload_time': datetime.now().isoformat(),
                'analyzed': False,
                'analysis': None
            }
            
            preview = text[:1000] + '...' if len(text) > 1000 else text
            
            return jsonify({
                'success': True,
                'file_id': file_id,
                'filename': filename,
                'type': ext,
                'preview': preview,
                'char_count': len(text)
            })
        
        elif request.form.get('url'):
            url = request.form.get('url')
            file_id = str(uuid.uuid4())
            
            text = extractor.extract_from_url(url)
            if text.startswith('[错误]'):
                return jsonify({'success': False, 'error': text})
            
            stored_files[file_id] = {
                'id': file_id,
                'filename': url.split('/')[-1][:50],
                'filepath': None,
                'text': text,
                'type': '.url',
                'url': url,
                'size': len(text),
                'upload_time': datetime.now().isoformat(),
                'analyzed': False,
                'analysis': None
            }
            
            preview = text[:1000] + '...' if len(text) > 1000 else text
            
            return jsonify({
                'success': True,
                'file_id': file_id,
                'filename': url,
                'type': '.url',
                'preview': preview,
                'char_count': len(text)
            })
        
        return jsonify({'success': False, 'error': '无效请求'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/files', methods=['GET'])
def list_files():
    files = []
    for fid, data in stored_files.items():
        files.append({
            'id': data['id'],
            'filename': data['filename'],
            'type': data['type'],
            'size': data['size'],
            'char_count': len(data['text']),
            'upload_time': data['upload_time'],
            'analyzed': data['analyzed']
        })
    return jsonify({'success': True, 'files': files})


@app.route('/api/file/<file_id>', methods=['GET'])
def get_file(file_id):
    if file_id not in stored_files:
        return jsonify({'success': False, 'error': '文件不存在'})
    
    data = stored_files[file_id]
    return jsonify({
        'success': True,
        'file': {
            'id': data['id'],
            'filename': data['filename'],
            'type': data['type'],
            'text': data['text'][:50000],
            'char_count': len(data['text']),
            'analyzed': data['analyzed'],
            'analysis': data['analysis']
        }
    })


@app.route('/api/file/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    if file_id not in stored_files:
        return jsonify({'success': False, 'error': '文件不存在'})
    
    data = stored_files[file_id]
    if data.get('filepath') and os.path.exists(data['filepath']):
        os.remove(data['filepath'])
    
    del stored_files[file_id]
    return jsonify({'success': True})


@app.route('/api/analyze', methods=['POST'])
def analyze_files():
    try:
        data = request.get_json()
        file_ids = data.get('file_ids', [])
        
        if not file_ids:
            return jsonify({'success': False, 'error': '请选择要分析的文件'})
        
        results = []
        for fid in file_ids:
            if fid not in stored_files:
                continue
            
            file_data = stored_files[fid]
            text = file_data['text']
            
            analysis = analyzer.analyze(text, {
                'filename': file_data['filename'],
                'source': file_data.get('url', '本地文件')
            })
            
            analysis['risks'] = risk_detector.detect(text, analysis)
            
            stored_files[fid]['analyzed'] = True
            stored_files[fid]['analysis'] = analysis
            
            results.append({
                'file_id': fid,
                'filename': file_data['filename'],
                'analysis': analysis
            })
        
        return jsonify({'success': True, 'results': results})
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/analyze/trend', methods=['POST'])
def analyze_trend():
    try:
        data = request.get_json()
        file_ids = data.get('file_ids', [])
        
        texts = []
        for fid in file_ids:
            if fid in stored_files:
                info = stored_files[fid]
                texts.append({
                    'id': fid,
                    'filename': info['filename'],
                    'text': info['text'],
                    'analysis': info.get('analysis', {})
                })
        
        trend_data = trend_analyzer.analyze(texts)
        
        return jsonify({'success': True, 'trend': trend_data})
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/compare', methods=['POST'])
def compare_files():
    try:
        data = request.get_json()
        file_ids = data.get('file_ids', [])
        
        if len(file_ids) < 2:
            return jsonify({'success': False, 'error': '至少需要2个文件进行比对'})
        
        file_list = []
        for fid in file_ids:
            if fid in stored_files:
                info = stored_files[fid]
                file_list.append({
                    'id': fid,
                    'filename': info['filename'],
                    'text': info['text'],
                    'analysis': info.get('analysis', {})
                })
        
        comparison = comparer.compare(file_list)
        
        return jsonify({'success': True, 'comparison': comparison})
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/search', methods=['GET'])
def search():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'success': False, 'error': '请提供搜索关键词'})
        
        results = []
        for fid, data in stored_files.items():
            text = data['text'].lower()
            if query.lower() in text:
                pos = text.find(query.lower())
                snippet = data['text'][max(0, pos-50):pos+len(query)+50]
                
                results.append({
                    'file_id': fid,
                    'filename': data['filename'],
                    'snippet': snippet,
                    'position': pos
                })
        
        return jsonify({'success': True, 'results': results, 'count': len(results)})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/export', methods=['POST'])
def export_report():
    try:
        data = request.get_json()
        file_ids = data.get('file_ids', [])
        export_format = data.get('format', 'word')
        
        if not file_ids:
            return jsonify({'success': False, 'error': '请选择要导出的文件'})
        
        analysis_results = []
        for fid in file_ids:
            if fid in stored_files:
                info = stored_files[fid]
                if info.get('analysis'):
                    analysis_results.append(info['analysis'])
        
        if not analysis_results:
            return jsonify({'success': False, 'error': '请先分析文件'})
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"policy_report_{timestamp}.{export_format}"
        filepath = os.path.join(app.config['EXPORT_FOLDER'], filename)
        
        result_path = exporter.export(analysis_results, filepath, export_format)
        
        return send_file(
            result_path,
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/export/preview', methods=['POST'])
def export_preview():
    try:
        data = request.get_json()
        file_ids = data.get('file_ids', [])
        export_format = data.get('format', 'word')
        
        if not file_ids:
            return jsonify({'success': False, 'error': '请选择要导出的文件'})
        
        analysis_results = []
        for fid in file_ids:
            if fid in stored_files:
                info = stored_files[fid]
                if info.get('analysis'):
                    analysis_results.append(info['analysis'])
        
        if not analysis_results:
            return jsonify({'success': False, 'error': '请先分析文件'})
        
        preview_html = exporter.generate_preview(analysis_results)
        
        return jsonify({'success': True, 'preview': preview_html})
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)


@app.route('/api/version', methods=['GET'])
def get_version():
    """获取版本信息"""
    import requests
    
    VERSION = '1.0.0'
    UPDATE_URL = 'https://api.github.com/repos/YOUR_USERNAME/policy-analyzer/releases/latest'
    
    result = {
        'current': VERSION,
        'latest': VERSION,
        'has_update': False,
        'download_url': None
    }
    
    try:
        response = requests.get(UPDATE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            latest_version = data.get('tag_name', 'v1.0.0').lstrip('v')
            
            def parse_version(v):
                return [int(x) for x in v.split('.')]
            
            latest = parse_version(latest_version)
            current = parse_version(VERSION)
            
            if latest > current:
                result['latest'] = latest_version
                result['has_update'] = True
                if data.get('assets'):
                    result['download_url'] = data['assets'][0].get('browser_download_url')
    except:
        pass
    
    return jsonify(result)
