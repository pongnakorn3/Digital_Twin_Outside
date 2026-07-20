import cv2
import winsound
from flask import Flask, render_template_string, Response, jsonify, send_file
from ultralytics import YOLO

app = Flask(__name__)

model = YOLO("yolov8n.pt")
video_path = 1  
cap = cv2.VideoCapture(video_path)

w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) if cap.isOpened() else 640
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) if cap.isOpened() else 480
wall_line_x = int(w * 0.35)
car_line_y = int(h * 0.6)

# เคลียร์ตัวแปรชุดใหม่ ตัดตัวที่มีปัญหาทิ้งไปเลยครับ
global_data = {
    "car_count": 0,
    "status": "NORMAL",
    "has_car": False,
    "has_person": False
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>CCTV Digital Twin 3D Dashboard</title>
    <style>
        body { margin: 0; font-family: sans-serif; background: #1a1a1a; color: white; display: flex; height: 100vh; overflow: hidden; }
        #left-panel { width: 40%; padding: 20px; display: flex; flex-direction: column; gap: 20px; box-sizing: border-box; background: #222; }
        #right-panel { width: 60%; position: relative; }
        .card { background: #333; padding: 15px; border-radius: 8px; }
        h2 { margin-top: 0; color: #00ffcc; }
        .danger { color: #ff3333; font-weight: bold; animation: blink 1s infinite; }
        .normal { color: #33ff33; font-weight: bold; }
        #cctv-stream { width: 100%; border-radius: 6px; background: #000; }
        #container3d { width: 100%; height: 100%; }
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
</head>
<body>

    <div id="left-panel">
        <div class="card">
            <h2>📹 กล้องวงจรปิด AI CCTV (2D)</h2>
            <img id="cctv-stream" src="/video_feed">
        </div>
        <div class="card">
            <h2>📊 ข้อมูลสถานะ Real-time</h2>
            <p style="font-size: 1.2rem;">จำนวนรถสะสม: <span id="car-count" style="color:#ffff00; font-weight:bold;">0</span> คัน</p>
            <p style="font-size: 1.2rem;">สถานะความปลอดภัย: <span id="status-text" class="normal">NORMAL</span></p>
        </div>
    </div>

    <div id="right-panel">
        <div id="container3d"></div>
    </div>

    <script>
        const container = document.getElementById('container3d');
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x1a1a1a);

        const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
        camera.position.set(0, 5, 8); 

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(container.clientWidth, container.clientHeight);
        container.appendChild(renderer.domElement);

        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;

        scene.add(new THREE.AmbientLight(0xffffff, 1.2)); 
        const dirLight = new THREE.DirectionalLight(0xffffff, 1.0);
        dirLight.position.set(5, 10, 5);
        scene.add(dirLight);

        const loader = new THREE.GLTFLoader();
        
        // 1. โหลดฉากลานจอดรถของคุณน้า
        loader.load('/model_3d', (gltf) => {
            scene.add(gltf.scene);
        });

        // 2. รถสปอร์ตสีขาวนวล (ตั้งพิกัดยกสูงไม่ให้จมพื้น)
        const carGeo = new THREE.BoxGeometry(1.5, 0.6, 0.8);
        const carMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.1 }); 
        const carMesh = new THREE.Mesh(carGeo, carMat);
        carMesh.position.set(0.5, 0.4, 1.5); 
        carMesh.visible = false;
        scene.add(carMesh);

        // 3. โหลดคนเลโก้จากไฟล์ lego.glb
        let personModel;
        loader.load('/person_model_real', (gltf) => {
            personModel = gltf.scene;
            personModel.position.set(-0.8, 0.1, 1.0); 
            personModel.scale.set(3.0, 3.0, 3.0); // ตัวใหญ่สะใจเห็นชัดแน่นอน
            personModel.visible = false; 
            scene.add(personModel);
        }, undefined, (err) => {
            console.error("โหลดไฟล์เลโก้ไม่ได้:", err);
        });

        // รับค่าสถานะเรียลไทม์เปิด-ปิดการมองเห็นโมเดล
        setInterval(() => {
            fetch('/get_status_data')
                .then(res => res.json())
                .then(data => {
                    document.getElementById('car-count').innerText = data.car_count;
                    const statusText = document.getElementById('status-text');
                    statusText.innerText = data.status;
                    statusText.className = data.status.includes('DANGER') ? 'danger' : 'normal';

                    if (carMesh) carMesh.visible = data.has_car;
                    if (personModel) personModel.visible = data.has_person;
                }).catch(err => console.error("ระบบดึงข้อมูล Real-time ติดขัด:", err));
        }, 150);

        function animate() {
            requestAnimationFrame(animate);
            controls.update();
            renderer.render(scene, camera);
        }
        animate();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/model_3d')
def get_model():
    return send_file("smart_parking_empty.glb", mimetype="model/gltf-binary")

@app.route('/person_model_real')
def get_person_model():
    return send_file("lego.glb", mimetype="model/gltf-binary")

@app.route('/get_status_data')
def get_status_data():
    return jsonify(global_data)

def generate_frames():
    # เพิ่มชุดนับรถแบบกันบั๊กให้ใช้งานได้ไหลลื่น
    tracked_car_ids = set()
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        results = model.track(frame, persist=True, show=False, classes=[0, 1, 2, 3, 5, 7])
        
        cv2.line(frame, (wall_line_x, 0), (wall_line_x, h), (0, 0, 255), 2)
        cv2.line(frame, (wall_line_x, car_line_y), (w, car_line_y), (255, 0, 0), 2)

        is_climbing = False
        global_data["has_car"] = False
        global_data["has_person"] = False

        if results[0].boxes.id is not None:
            class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)

            for box, class_id, track_id in zip(boxes, class_ids, track_ids):
                x1, y1, x2, y2 = box
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                if class_id == 0:  
                    global_data["has_person"] = True
                    if cx < wall_line_x:
                        is_climbing = True
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 3)
                    else:
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

                elif class_id in [1, 2, 3, 5, 7]:  
                    global_data["has_car"] = True
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 255, 0), 2)
                    
                    # ถ้ารถข้ามเส้นจอดลงมาข้างล่าง ให้นับจำนวนรถสะสมเพิ่ม
                    if cx > wall_line_x and cy > car_line_y:
                        if track_id not in tracked_car_ids:
                            tracked_car_ids.add(track_id)
                            winsound.Beep(2000, 200) # เสียงติ๊ดเตือนเวลารถเข้าช่อง
                            
        global_data["car_count"] = len(tracked_car_ids)

        if is_climbing:
            global_data["status"] = "🚨 DANGER! WALL CLIMBING"
        else:
            global_data["status"] = "NORMAL"

        cv2.putText(frame, f"Vehicles: {global_data['car_count']}", (w - 200, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        
        ret, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9999, debug=False)