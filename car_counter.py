import cv2
from ultralytics import YOLO

# =====================================================================
# 1. ตั้งค่าโมเดลและช่องทางรับภาพจากกล้อง iPad (ผ่านสาย USB/Type-C)
# =====================================================================
model = YOLO("yolov8n.pt")

# เปลี่ยนจาก URL มาใช้ "ตัวเลขดัชนีกล้อง" ของระบบแทน
# หากคอมไม่มี WebCam เลย -> ใส่เลข 0
# หากเป็น Notebook และเปิดแล้วเจอคอมตัวเอง -> ลองสลับเป็นเลข 1 หรือ 2 หรือ 3 ดูครับ
video_path = 1

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("❌ Error: ไม่สามารถเปิดกล้องได้ กรุณาลองเปลี่ยนเลข video_path เป็น 1, 2 หรือ 3")
    exit()

w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# =====================================================================
# 2. ตั้งค่าระบบนับรถ
# =====================================================================
line_y = int(h * 0.6)  # เส้นแบ่งเลนอยู่ที่ 60% ของความสูงจอ

tracked_ids = set()
car_count = 0

print("🚀 ระบบเริ่มทำงานแบบสตรีมตรงผ่านสายแล้ว... กดปุ่ม 'q' ที่หน้าต่างวิดีโอเพื่อปิด")

# =====================================================================
# 3. ลูปประมวลผล Real-time
# =====================================================================
while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("⚠️ ไม่สามารถดึงเฟรมภาพจากกล้องได้")
        break

    # สั่ง YOLO ตรวจจับและ Tracking
    results = model.track(frame, persist=True, show=False, classes=[2, 3, 5, 7])

    # วาดเส้นแบ่งเลนสีน้ำเงิน
    cv2.line(frame, (0, line_y), (w, line_y), (255, 0, 0), 3)

    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.cpu().numpy().astype(int)
        class_ids = results[0].boxes.cls.cpu().numpy().astype(int)

        for box, track_id, class_id in zip(boxes, track_ids, class_ids):
            x1, y1, x2, y2 = box
            
            # จุดศูนย์กลางรถ
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            # วาดกรอบและป้ายกำกับ
            label = f"{model.names[class_id]} ID:{track_id}"
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
            cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            # ตรรกะตรวจจับแบบขยายช่วงพิกเซล (กันเฟรมกระโดด)
            if abs(cy - line_y) < 30 and track_id not in tracked_ids:
                tracked_ids.add(track_id)
                car_count += 1
                print(f"🚗 รถวิ่งผ่านเส้น! จำนวนสะสม: {car_count} คัน")

    # แสดงผลจำนวนรถบนหน้าจอ
    cv2.putText(frame, f"Total Vehicles: {car_count}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

    cv2.imshow("CCTV Digital Twin - Car Counting", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"👋 ปิดโปรแกรมเรียบร้อยแล้ว นับได้ทั้งหมด: {car_count} คัน")