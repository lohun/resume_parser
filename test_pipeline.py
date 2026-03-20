import io
import json
import base64
from app import create_app

def main():
    print("Starting integration test using Flask Test Client...")
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    # Create a small valid PDF file
    pdf_base64 = "JVBERi0xLjEKJcKlwrQKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZwovUGFnZXMgMiAwIFIKPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzCi9LaWRzIFszIDAgUl0KL0NvdW50IDEKPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UKL1BhcmVudCAyIDAgUgovTWVkaWFCb3ggWzAgMCA2MTIgNzkyXQovUmVzb3VyY2VzIDw8IC9Gb250IDw8IC9GMSA0IDAgUiA+PiA+PgovQ29udGVudHMgNSAwIFIKPj4KZW5kb2JqCjQgMCBvYmoKPDwgL1R5cGUgL0ZvbnQKL1N1YnR5cGUgL1R5cGUxCi9CYXNlRm9udCAvSGVsdmV0aWNhCj4+CmVuZG9iago1IDAgb2JqCjw8IC9MZW5ndGggODkgPj4Kc3RyZWFtCkJUCi9GMSAyNCBUZgo1MCA3MDAgVGQKKE15IE5hbWUgaXMgSm9obiBEb2UuIEkgYW0gYSBTb2Z0d2FyZSBFbmdpbmVlciBpbiBQeXRob24uKSBUagpFVAplbmRzdHJlYW0KZW5kb2JqCnhyZWYKMCA2CjAwMDAwMDAwMDAgNjU1MzUgZiAKMDAwMDAwMDEyMSAwMDAwMCBuIAowMDAwMDAwMDgxIDAwMDAwIG4gCjAwMDAwMDAxMzUgMDAwMDAgbiAKMDAwMDAwMDI1OCAwMDAwMCBuIAowMDAwMDAwMjk2IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNgovUm9vdCAxIDAgUgo+PgpzdGFydHhyZWYKNTEyCiUlRU9GCg=="
    pdf_bytes = base64.b64decode(pdf_base64)
    
    data = {
        'url': 'http://example.com/',
        'resume': (io.BytesIO(pdf_bytes), 'dummy_resume.pdf')
    }
    
    print("Sending POST request to /analyze...")
    response = client.post('/analyze', data=data, content_type='multipart/form-data')
    
    print(f"Status Code: {response.status_code}")
    print("Response data:")
    try:
        data_res = json.loads(response.data)
        print(json.dumps(data_res, indent=2))
        if response.status_code == 200 and data_res.get('status') == 'success':
            print("Test PASSED.")
        else:
            print("Test FAILED.")
    except Exception as e:
        print(f"Failed to parse response JSON: {response.data}")

if __name__ == '__main__':
    main()
