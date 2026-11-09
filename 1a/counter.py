import openstack
from flask import Flask, jsonify

conn = openstack.connect(cloud='xerces')

CONTAINER  = "capybara-container"
OBJECT_NAME = "nbrvisitors.txt"

app = Flask(__name__)

@app.route('/')

def handle_get():

    # Read current number of visitors from your Swift container 
    response = conn.object_store.download_object(container=CONTAINER, obj=OBJECT_NAME)
    n = int(response.decode('utf-8').strip())

    # Increment by 1
    n += 1

    # Write your new number of visitors to your Swift container 
    conn.object_store.upload_object(
            container=CONTAINER,
            name=OBJECT_NAME,
            data=str(n),
            content_type='text/plain')
    return jsonify(value=n)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

