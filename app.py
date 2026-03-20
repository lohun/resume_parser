import os
import threading
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from config import Config
from modules.logger_config import setup_logger
from modules.pdf_processor import extract_pdf_text
from modules.scraper import scrape_job_description
from modules.rag_pipeline import process_and_store_resume, retrieve_relevant_chunks, cleanup_session_data
from modules.llm_analyzer import analyze_resume

logger = setup_logger('flask_app', 'app.log')

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['CHROMA_DB_PATH'], exist_ok=True)

    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    @app.route('/', methods=['GET'])
    def index():
        return render_template('index.html')

    @app.route('/analyze', methods=['POST'])
    def analyze():
        try:
            url = request.form.get('url')
            if 'resume' not in request.files:
                return jsonify({"error": "No resume file provided"}), 400
                
            file = request.files['resume']
            if file.filename == '':
                return jsonify({"error": "No selected file"}), 400
                
            if not allowed_file(file.filename):
                return jsonify({"error": "Invalid file format. Only PDF is allowed."}), 400

            if not url:
                return jsonify({"error": "Job description URL is required"}), 400

            # 1. Save File
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # 2. Extract Text from PDF
            resume_text = extract_pdf_text(filepath)
            
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
                
            if not resume_text:
                return jsonify({"error": "Could not extract text from the provided PDF."}), 400
                
            # 3. Scrape Job Description
            job_desc_text = scrape_job_description(url)
            if not job_desc_text:
                return jsonify({"error": "Could not scrape the provided URL."}), 400

            # 4. RAG Pipeline
            session_id = process_and_store_resume(resume_text)
            if not session_id:
                return jsonify({"error": "Failed to process resume internally."}), 500
                
            relevant_chunks = retrieve_relevant_chunks(session_id, job_desc_text, top_k=5)
            
            if not relevant_chunks:
                cleanup_session_data(session_id)
                return jsonify({"error": "Failed to retrieve relevant context from resume."}), 500

            # 5. LLM Analysis
            analysis_result = analyze_resume(relevant_chunks, job_desc_text)
            
            # 6. Cleanup session
            cleanup_session_data(session_id)
            
            return jsonify({
                "status": "success",
                "session_id": session_id,
                "analysis": analysis_result
            })

        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}", exc_info=True)
            return jsonify({"error": "An internal error occurred during processing."}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
