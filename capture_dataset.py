import cv2
import os

output_dir = r"D:\digital twin cctv\toy_car_images"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# ดึงภาพผ่านโหมดสากลของ Windows (มักใช้ได้ผลดีกับโปรแกรมจำลองกล้องอย่าง Iriun)
video_path = 1
cap = cv2.VideoCapture(video_path)

img_counter = 0
print("==================================================")
print("📸 สั่งรันกล้องระบบทางอ้อมเรียบร้อย")
print("👉 สังเกตหน้าต่างเด้งขึ้นมา ถ้าภาพขึ้นแล้ว")
print("👉 กดปุ่ม 's' เพื่อเซฟภาพเข้า Drive D")
print("👉 กดปุ่ม 'q' เพื่อปิด")
print("==================================================")

while True:
    ret, frame = cap.read()
    if not ret:
        # ถ้าเปิดเลข 1 แล้วภาพไม่มา ระบบจะแอบสลับไปลองเลข 0 ให้อัตโนมัติในลูป
        cap.release()
        video_path = 0 if video_path == 1 else 1
        cap = cv2.VideoCapture(video_path)
        continue

    cv2.imshow("Dataset Capturing...", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        img_name = os.path.join(output_dir, f"toy_car_{img_counter}.jpg")
        cv2.imwrite(img_name, frame)
        print(f"💾 บันทึกรูปภาพสำเร็จ! -> toy_car_{img_counter}.jpg")
        img_counter += 1
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()