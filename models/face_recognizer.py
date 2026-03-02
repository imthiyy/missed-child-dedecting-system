import cv2
import os
from datetime import datetime
from deepface import DeepFace

# Load Haar Cascade face detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
)

def recognize_face(video_path, child_image_path, child_id, camera_name, location):

    print("\n🔍 Starting Missing Child Search")
    print(f"Video: {video_path}")
    print(f"Child Image: {child_image_path}")

    # Open video
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("❌ Error: Cannot open video")
        return False, None

    found = False
    snapshot_path = None

    frame_count = 0
    match_count = 0

    # Faster and accurate settings
    FRAME_SKIP = 15
    REQUIRED_MATCHES = 2

    # Ensure snapshot folder exists
    snapshot_folder = "static/snapshots"
    os.makedirs(snapshot_folder, exist_ok=True)

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:
            print("✅ Video processing complete")
            break

        frame_count += 1

        # Skip frames for faster processing
        if frame_count % FRAME_SKIP != 0:
            continue

        print(f"🧠 Analyzing frame {frame_count}")

        # Resize frame for faster processing
        frame = cv2.resize(frame, (480, 360))

        # Detect faces
        faces = face_cascade.detectMultiScale(
            frame,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(30, 30)
        )

        print(f"👤 Faces detected: {len(faces)}")

        # Loop through detected faces
        for (x, y, w, h) in faces:

            try:
                # Crop face
                face = frame[y:y+h, x:x+w]

                # Resize face (FIX FOR YOUR ERROR)
                face = cv2.resize(face, (160, 160))

                # Verify face using DeepFace
                result = DeepFace.verify(
                    face,
                    child_image_path,
                    enforce_detection=False,
                    model_name="Facenet512",
                    detector_backend="retinaface"
                )

                verified = result.get("verified", False)
                distance = result.get("distance", None)

                print(f"Distance: {distance}")
                print(f"Verified: {verified}")

                if verified:

                    match_count += 1

                    print(f"Match count: {match_count}/{REQUIRED_MATCHES}")

                    # Confirm after required matches
                    if match_count >= REQUIRED_MATCHES:

                        found = True

                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                        snapshot_path = os.path.join(
                            snapshot_folder,
                            f"child_{child_id}_{timestamp}.jpg"
                        )

                        cv2.imwrite(snapshot_path, frame)

                        print("\n🚨 ALERT: Missing child FOUND!")
                        print(f"Snapshot saved: {snapshot_path}")
                        print(f"Camera: {camera_name}")
                        print(f"Location: {location}")

                        break

            except Exception as e:
                print("⚠️ Face verification error:", e)

        if found:
            break

    cap.release()

    print(f"\n📊 Total frames analyzed: {frame_count}")

    if not found:
        print("❌ No match found")

    return found, snapshot_path