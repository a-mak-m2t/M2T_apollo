import cv2
from ultralytics import YOLO

# ==========================================
# 第一部分：系統模式與參數設定
# ==========================================

# 1. 選擇執行模式 (老師/學生可以在這裡切換)
# 設為 'video'  -> 讀取預先錄製的影片
# 設為 'webcam' -> 使用電腦鏡頭或 USB Cam
RUN_MODE = 'video' # 可切換為 'webcam' 以使用即時鏡頭

VIDEO_PATH = "test_traffic.mp4" # 影片檔案路徑
CAM_INDEX = 0                   # 鏡頭編號：0 通常是筆電內建鏡頭，1 通常是外接 USB Cam

# 2. 物理常數與預警設定
KNOWN_HEIGHT = 1.75  # 行人平均高度 (米)
FOCAL_LENGTH = 800  # 相機焦距
WARNING_DISTANCE = 3.5  # 危險距離：3.5米內視為危險

# 3. 載入輕量級模型
print("正在載入 AI 模型...")
model = YOLO('yolov8n.pt')

# ==========================================
# 第二部分：初始化影像輸入源
# ==========================================

if RUN_MODE == 'video':
    cap = cv2.VideoCapture(VIDEO_PATH)
    print(f"啟動【影片模式】，讀取檔案: {VIDEO_PATH}")
elif RUN_MODE == 'webcam':
    cap = cv2.VideoCapture(CAM_INDEX)
    print(f"啟動【即時鏡頭模式】，開啟鏡頭編號: {CAM_INDEX}")
else:
    raise ValueError("模式設定錯誤！請設定為 'video' 或 'webcam'")

# 獲取畫面尺寸，用於畫車道線
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# 動態設定車道防撞區域 (畫面的中間 1/3 區域)
LANE_LEFT = int(width * 0.33)
LANE_RIGHT = int(width * 0.66)

# ==========================================
# 第三部分：核心主迴圈 (即時處理每一幀畫面)
# ==========================================

print("系統啟動中... (按下 'q' 鍵可結束程式)")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("影像讀取結束或發生錯誤。")
        break

    # 1. AI 追蹤 (只追蹤人 class=0)
    results = model.track(frame, persist=True, classes=[0], tracker="botsort.yaml", verbose=False)

    # 2. 畫出虛擬車道線 (讓學生直觀看到防撞區域)
    cv2.line(frame, (LANE_LEFT, 0), (LANE_LEFT, height), (255, 255, 0), 2)
    cv2.line(frame, (LANE_RIGHT, 0), (LANE_RIGHT, height), (255, 255, 0), 2)

    # 3. 處理偵測結果
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        track_ids = results[0].boxes.id.int().cpu().numpy()

        for box, track_id in zip(boxes, track_ids):
            x1, y1, x2, y2 = map(int, box)

            # --- 距離估算數學 ---
            pixel_height = y2 - y1
            # 避免除以零的錯誤
            if pixel_height > 0:
                distance = (KNOWN_HEIGHT * FOCAL_LENGTH) / pixel_height
            else:
                distance = 99.9

            # --- 防撞預警邏輯 ---
            center_x = (x1 + x2) // 2
            in_lane = LANE_LEFT < center_x < LANE_RIGHT
            is_danger = distance < WARNING_DISTANCE and in_lane

            # --- 視覺化呈現 ---
            if is_danger:
                color = (0, 0, 255) # 紅色
                status_text = f"BRAKE! {distance:.1f}m"
                # 畫面中央大字警告
                cv2.putText(frame, "DANGER! BRAKE!", (width//2 - 200, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
            else:
                color = (0, 255, 0) # 綠色
                status_text = f"ID:{track_id} {distance:.1f}m"

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            cv2.putText(frame, status_text, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # 4. 本機端顯示即時畫面
    cv2.imshow("AI Smart Traffic System", frame)

    # 5. 設定退出機制 (按下鍵盤 'q' 鍵退出)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("接收到退出指令，正在關閉系統...")
        break

# ==========================================
# 釋放資源與關閉視窗
# ==========================================
cap.release()
cv2.destroyAllWindows()
print("系統已安全關閉。")
