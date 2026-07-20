from ultralytics import YOLO
import cv2

# 1. โหลดโมเดล YOLOv8
model = YOLO("yolov8n.pt")

# 2. เปลี่ยนมาใช้กล้อง iPad ผ่าน Iriun Webcam (เปลี่ยนจาก 0 เป็น 1)
video_path = 1
cap = cv2.VideoCapture(video_path)

# ตั้งค่า Buffer ให้แสดงผลลื่นและลดอาการหน่วงสะสม
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    print("❌ Error: ไม่สามารถเปิดกล้องจาก iPad ได้ กรุณาตรวจสอบโปรแกรม Iriun หรือลองเปลี่ยนเลข video_path เป็นเลขอื่น")
    exit()

print("🚀 ระบบตรวจจับบุคคลผ่าน iPad เริ่มทำงานแล้ว... กดปุ่ม 'q' เพื่อปิด")

# 3. ลูปประมวลผลหลัก
while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ สัญญาณกล้องขาดหาย")
        break

    # ใช้คำสั่ง track แทนการเรียกปกติ เพื่อช่วยระบบติดตามเป้าหมายได้นิ่งขึ้น (กรองเฉพาะคน คลาส 0)
    results = model.track(frame, persist=True, show=False, classes=[0])

    person_boxes = []

    # ค้นหาตำแหน่งกล่องของคนทั้งหมดในเฟรม
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        
        for box in boxes:
            x1, y1, x2, y2 = map(int, box[:4])
            person_boxes.append((x1, y1, x2, y2))

    person_count = len(person_boxes)

    # เงื่อนไข: ถ้ามีคนตั้งแต่ 2 คนขึ้นไปจะถือว่าเป็นพื้นที่อันตราย (DANGER)
    danger = person_count >= 2

    # วาดกรอบสี่เหลี่ยมรอบตัวคน
    for (x1, y1, x2, y2) in person_boxes:
        color = (0, 0, 255) if danger else (0, 255, 0)  # แดงถ้าอันตราย / เขียวถ้าปกติ

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        text = "DANGER" if danger else "PERSON"
        cv2.putText(frame, text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    # ส่วนแสดงผลข้อความบน Dashboard มุมซ้ายบน
    # 1. แสดงจำนวนคนปัจจุบัน
    cv2.putText(
        frame,
        f"People: {person_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )

    # 2. แสดงสถานะความปลอดภัย
    if danger:
        cv2.putText(frame, "STATUS: DANGER!", (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    else:
        cv2.putText(frame, "STATUS: NORMAL", (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

    # เปิดหน้าต่างแสดงผล
    cv2.imshow("CCTV Digital Twin - Security Tracking", frame)

    # กด 'q' เพื่อออกจากโปรแกรม
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# เคลียร์หน่วยความจำระบบเมื่อปิดการทำงาน
cap.release()
cv2.destroyAllWindows()
print("👋 ปิดระบบตรวจจับเรียบร้อย")