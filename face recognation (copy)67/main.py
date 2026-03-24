from flask import Flask, render_template, Response, redirect, url_for
import cv2
import face_recognition
import os
import json

app = Flask(__name__)

# Paths
folder_path = "public/uploads"  # Folder containing images for face recognition
json_file_path = "public/dataBase/db.json"  # Path to the JSON file

# Lists to store the face encodings and names
FaceEncoding = []
FaceName = []

# Global variable to track if a face is detected
face_detected = False

def update_attendance_in_json(name):
    try:
        # Read the current JSON data
        with open(json_file_path, 'r') as file:
            data = json.load(file)

        # Update the attendance for the matching name
        updated = False
        for filename, details in data.items():
            if details.get("name") == name:
                details["attendance"] = details.get("attendance", 0) + 1  # Increment attendance by 1
                updated = True
                break

        if not updated:
            print(f"[INFO] Name '{name}' not found in JSON data.")

        # Write the updated JSON back to the file
        with open(json_file_path, 'w') as file:
            json.dump(data, file, indent=4)
        print(f"[INFO] Attendance incremented for {name}.")
    except Exception as e:
        print(f"[ERROR] Unable to update JSON file: {e}")


# Set to store names of people whose attendance has been marked
attendance_marked = set()

# Function to encode faces from images in the folder and map them with names from JSON
def encode_faces():
    global FaceEncoding, FaceName

    # Load JSON data
    try:
        with open(json_file_path, 'r') as file:
            json_data = json.load(file)
    except Exception as e:
        print(f"[ERROR] Unable to load JSON file: {e}")
        json_data = {}

    # Process each image in the folder
    for filename in os.listdir(folder_path):
        if filename.endswith((".jpg", ".jpeg", ".png")):
            image_path = os.path.join(folder_path, filename)
            try:
                # Load and encode the image
                image = face_recognition.load_image_file(image_path)
                encodings = face_recognition.face_encodings(image)

                if encodings:  # If faces are detected
                    encoding = encodings[0]
                    FaceEncoding.append(encoding)

                    # Get the name from the JSON file using the filename as the key
                    name = json_data.get(filename, {}).get("name", "Unknown")
                    FaceName.append(name)

                    print(f"[INFO] Successfully encoded face from {filename}, Name: {name}")
                else:
                    print(f"[INFO] No faces found in {filename}")
            except Exception as e:
                print(f"[ERROR] Unable to process image {filename}: {e}")

# Initialize face encodings on app start
encode_faces()

# Initialize webcam
cam = cv2.VideoCapture(0)

if not cam.isOpened():
    print("[ERROR] Webcam not accessible. Check your camera device.")

# Function to generate frames for video feed
def generate_frames():
    global face_detected  # Access global variable

    while True:
        ret, frame = cam.read()
        if not ret:
            print("[ERROR] Failed to read frame from webcam.")
            break

        # Detect face locations and encodings in the current frame
        faceLocation = face_recognition.face_locations(frame)
        face_encodings = face_recognition.face_encodings(frame, faceLocation)

        face_detected = False  # Reset the face detected flag for each frame

        for (top, right, bottom, left), face_encoding in zip(faceLocation, face_encodings):
            matches = face_recognition.compare_faces(FaceEncoding, face_encoding)
            name = "Unknown"
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)

            if True in matches:
                first_match_index = matches.index(True)
                name = FaceName[first_match_index]
                face_detected = True  # Set face_detected to True if a face is matched

                # If attendance is not marked, mark it and change the text
                if name not in attendance_marked:
                    attendance_marked.add(name)
                    update_attendance_in_json(name)
                    message = "Your attendance has been marked"
                    cv2.putText(frame, message, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

                else:
                    message = f"Welcome back, {name}"
                    cv2.putText(frame, message, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0))


                # Draw rectangle and message on the frame
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            else:
                message = "Unknown face"

            # Display message above the face
                cv2.putText(frame, message, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

        # Encode the frame in JPEG format
        try:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        except Exception as e:
            print(f"[ERROR] Failed to encode frame: {e}")
            break

@app.route('/')
def index():
    return render_template('home.html')  # HTML page to display video

@app.route('/video_feed')
def video_feed():
    # Check if face is detected, and if so, redirect to google.com
    global face_detected
    if face_detected:
        # Redirect to Google if a face is detected
        return redirect("https://www.google.com")
    
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("[INFO] Starting Flask app...")
    app.run(debug=True)
