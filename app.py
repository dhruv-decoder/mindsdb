
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/getfiles', methods=['GET'])
def get_files():
    # Get parameters from URL
    auth_token = request.args.get('auth_token')
    location = request.args.get('location', '/home/user')  # default location
    max_objects = int(request.args.get('max_objects', 10))  # default 10
    offset = int(request.args.get('offset', 0))  # default 0
    
    # Check auth token
    if not auth_token:
        return jsonify(-1)  # Return -1 for auth failure
    
    if auth_token != "test123":
        return jsonify(-1)  # Return -1 for auth failure
    
    # Mock some files with proper format that your handler expects
    all_files = [
        {"filename": "document1.txt", "size": 1024, "modified_date": "2024-01-15T10:30:00"},
        {"filename": "document2.pdf", "size": 2048, "modified_date": "2024-01-16T14:20:00"},
        {"filename": "image1.jpg", "size": 3072, "modified_date": "2024-01-17T09:15:00"},
        {"filename": "data.csv", "size": 4096, "modified_date": "2024-01-18T16:45:00"},
        {"filename": "report.docx", "size": 5120, "modified_date": "2024-01-19T11:30:00"},
        {"filename": "presentation.pptx", "size": 6144, "modified_date": "2024-01-20T12:00:00"},
        {"filename": "spreadsheet.xlsx", "size": 7168, "modified_date": "2024-01-21T13:30:00"},
        {"filename": "archive.zip", "size": 8192, "modified_date": "2024-01-22T14:45:00"}
    ]
    
    # Apply offset and limit
    start_index = offset
    end_index = start_index + max_objects
    files_to_return = all_files[start_index:end_index]
    
    # Calculate next offset
    next_offset = end_index if end_index < len(all_files) else -1
    
    # Return response in the format your handler expects
    return jsonify({
        "files": files_to_return,
        "next_offset": next_offset,
        "location": location,
        "status": len(files_to_return)
    })

@app.route('/')
def home():
    return '''
    <h1>Test API Server for MindsDB</h1>
    <p>Test the API by clicking these links:</p>
    <ul>
        <li><a href="/getfiles?auth_token=test123&location=/documents&max_objects=3">Valid request (3 files)</a></li>
        <li><a href="/getfiles?auth_token=test123&max_objects=2">Valid request (2 files)</a></li>
        <li><a href="/getfiles?auth_token=test123&location=/documents&max_objects=3&offset=3">Pagination test (offset=3)</a></li>
        <li><a href="/getfiles?auth_token=wrong">Invalid auth token (returns -1)</a></li>
        <li><a href="/getfiles">No auth token (returns -1)</a></li>
    </ul>
    <h2>For MindsDB:</h2>
    <p>Use auth_token: <code>test123</code></p>
    <p>API URL: <code>http://localhost:5000</code></p>
    '''

if __name__ == '__main__':
    print("Starting Flask server...")
    print("Go to: http://localhost:5000")
    app.run(debug=True, port=5000)