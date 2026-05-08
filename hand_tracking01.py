gaichengimport cv2
import mediapipe as mp
import numpy as np
import math
from enum import Enum
import pyautogui

class Gesture(Enum):
    UNKNOWN = 0
    FIST = 1
    FIVE = 2
    OK = 3
    SCISSORS = 4
    THUMB_UP = 5
    THUMB_DOWN = 6
    WAVE = 7
    SWIPE_LEFT = 8
    SWIPE_RIGHT = 9
    PINCH = 10
# 初始化 MediaPipe Hands 解决方案
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
# 配置 Hands 模型
# max_num_hands=2: 最多检测两只手
# min_detection_confidence: 检测置信度阈值
# min_tracking_confidence: 追踪置信度阈值
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
# 手势识别函数
def recognize_gesture(landmarks):
    # 计算手指弯曲角度
    angles = []
    for finger in [mp_hands.HandLandmark.INDEX_FINGER, mp_hands.HandLandmark.MIDDLE_FINGER, 
                  mp_hands.HandLandmark.RING_FINGER, mp_hands.HandLandmark.PINKY]:
        # 计算每根手指的弯曲角度
        angle = calculate_finger_angle(landmarks, finger)
        angles.append(angle)
    
    # 手势判断逻辑
    if all(angle > 160 for angle in angles):
        return Gesture.FIVE
    elif angles[0] < 90 and angles[1] > 160 and angles[2] > 160 and angles[3] > 160:
        return Gesture.OK
    elif angles[0] < 90 and angles[1] < 90 and angles[2] > 160 and angles[3] > 160:
        return Gesture.SCISSORS
    elif angles[0] < 90 and angles[1] < 90 and angles[2] < 90 and angles[3] < 90:
        return Gesture.FIST
    elif angles[0] < 90 and angles[1] > 160 and angles[2] > 160 and angles[3] < 90:
        return Gesture.PINCH
    else:
        return Gesture.UNKNOWN

def calculate_finger_angle(landmarks, finger):
    # 获取手指三个关键点
    tip = landmarks.landmark[finger.TIP]
    pip = landmarks.landmark[finger.PIP]
    mcp = landmarks.landmark[finger.MCP]
    
    # 计算向量
    vec1 = (pip.x - mcp.x, pip.y - mcp.y)
    vec2 = (tip.x - pip.x, tip.y - pip.y)
    
    # 计算角度
    dot = vec1[0]*vec2[0] + vec1[1]*vec2[1]
    det = vec1[0]*vec2[1] - vec1[1]*vec2[0]
    angle = math.degrees(math.atan2(det, dot))
    
    return abs(angle)

# 初始化摄像头，0 通常代表默认的内置摄像头
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: 无法访问摄像头。")
    exit()
while cap.isOpened():
    try:
        # 读取摄像头的一帧图像
        success, image = cap.read()
        if not success:
            print("Warning: 忽略空的摄像头帧。")
            continue

        # 为了更自然的交互体验，水平翻转图像
        image = cv2.flip(image, 1)
        # 创建绘图画布
        if 'canvas' not in globals():
            canvas = np.zeros((image.shape[0], image.shape[1], 3), dtype=np.uint8)
            current_color = (255, 255, 255)  # 默认白色

        # 将图像的 BGR 颜色空间转换为 RGB，因为 MediaPipe 使用 RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        # 处理图像并检测手部
        results = hands.process(image_rgb)

        # 更新画布
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 获取食指尖坐标
                index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                h, w, _ = image.shape
                cx, cy = int(index_finger_tip.x * w), int(index_finger_tip.y * h)

                # 绘制轨迹（更流畅的画笔效果）
                if 'prev_point' in globals():
                    cv2.line(canvas, prev_point, (cx, cy), current_color, 5)
                prev_point = (cx, cy)
                cv2.circle(canvas, (cx, cy), 5, current_color, -1)

                # 手势切换颜色
                gesture = recognize_gesture(hand_landmarks)
                if gesture == Gesture.THUMB_UP:
                    current_color = (0, 0, 255)  # 红色
                elif gesture == Gesture.THUMB_DOWN:
                    current_color = (0, 255, 0)  # 绿色
                elif gesture == Gesture.OK:
                    current_color = (255, 0, 0)  # 蓝色

        # 合并画布和摄像头图像
        image = cv2.addWeighted(image, 0.7, canvas, 0.3, 0)
        # 将图像的 BGR 颜色空间转换为 RGB，因为 MediaPipe 使用 RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        # 处理图像并检测手部
        results = hands.process(image_rgb)
        # 如果检测到手
        if results.multi_hand_landmarks:
            # 遍历每一只检测到的手
            for hand_landmarks in results.multi_hand_landmarks:
                # 手势识别
                gesture = recognize_gesture(hand_landmarks)
                # 在图像上绘制手部关节点和连接线
                mp_draw.draw_landmarks(
                    image, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                )
                # --- 互动功能：高亮显示食指尖 ---
                # 获取食指尖的坐标 (索引为 8)
                index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                # 获取图像尺寸以将归一化坐标转换为像素坐标
                h, w, c = image.shape
                cx, cy = int(index_finger_tip.x * w), int(index_finger_tip.y * h)
                # 在食指尖位置画一个蓝色实心圆
                cv2.circle(image, (cx, cy), 15, (255, 0, 0), cv2.FILLED)
                # 在食指尖旁边显示坐标信息
                cv2.putText(image, f'({cx}, {cy}) {gesture.name}', (cx + 20, cy), cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 255), 1)

        # 显示处理后的图像
        cv2.imshow('双手及十指实时追踪互动软件', image)
        # 按 'q' 键退出循环
        if cv2.waitKey(5) & 0xFF == ord('q'):
            break

        # 应用控制
        if results.multi_hand_landmarks:
            fist_count = 0
            for hand_landmarks in results.multi_hand_landmarks:
                gesture = recognize_gesture(hand_landmarks)
                if gesture == Gesture.FIVE:
                    # 播放/暂停
                    pyautogui.press('space')
                elif gesture == Gesture.OK:
                    # 切换幻灯片
                    pyautogui.press('right')
                elif gesture == Gesture.FIST:
                    fist_count += 1
                    # 重置画布和3D参数
                    if 'canvas' in globals():
                        canvas.fill(0)
                    global rotation, scale, translation
                    rotation = [0, 0, 0]
                    scale = 1.0
                    translation = [0, 0]
                elif gesture == Gesture.PINCH:
                    # 缩放控制
                    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
                    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    distance = math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)
                    scale = max(0.5, min(2.0, distance * 2))
                elif gesture == Gesture.SWIPE_LEFT:
                    # 左滑控制
                    translation[0] -= 10
                elif gesture == Gesture.SWIPE_RIGHT:
                    # 右滑控制
                    translation[0] += 10
    except Exception as e:
        print(f"Error: {e}")
        break
                    # 切换幻灯片
                    pyautogui.press('right')
                elif gesture == Gesture.FIST:
                    fist_count += 1
                    # 重置画布和3D参数
                    if 'canvas' in globals():
                        canvas.fill(0)
                    global rotation, scale, translation
                    rotation = [0, 0, 0]
                    scale = 1.0
                    translation = [0, 0]
                elif gesture == Gesture.PINCH:
                    # 缩放控制
                    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
                    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    distance = math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)
                    scale = max(0.5, min(2.0, distance * 2))
                elif gesture == Gesture.SWIPE_LEFT:
                    # 左滑控制
                    translation[0] -= 10
                elif gesture == Gesture.SWIPE_RIGHT:
                    # 右滑控制
                    translation[0] += 10
                    scale = 1.0
                    translation = [0, 0]
            # 如果两只手都是 FIST 手势，则退出程序
            if fist_count >= 2:
                break

    except Exception as e:
        print(f"Error: {e}")
        break
    # 为了更自然的交互体验，水平翻转图像
    image = cv2.flip(image, 1)
    # 创建绘图画布
    if 'canvas' not in globals():
        canvas = np.zeros((image.shape[0], image.shape[1], 3), dtype=np.uint8)
        current_color = (255, 255, 255)  # 默认白色
    
    # 将图像的 BGR 颜色空间转换为 RGB，因为 MediaPipe 使用 RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    # 处理图像并检测手部
    results = hands.process(image_rgb)
    
    # 更新画布
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # 获取食指尖坐标
            index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            h, w, _ = image.shape
            cx, cy = int(index_finger_tip.x * w), int(index_finger_tip.y * h)
            
            # 绘制轨迹
            cv2.circle(canvas, (cx, cy), 5, current_color, -1)
            
            # 手势切换颜色
            gesture = recognize_gesture(hand_landmarks)
            if gesture == Gesture.THUMB_UP:
                current_color = (0, 0, 255)  # 红色
            elif gesture == Gesture.THUMB_DOWN:
                current_color = (0, 255, 0)  # 绿色
            elif gesture == Gesture.OK:
                current_color = (255, 0, 0)  # 蓝色
    
    # 合并画布和摄像头图像
    image = cv2.addWeighted(image, 0.7, canvas, 0.3, 0)
    # 将图像的 BGR 颜色空间转换为 RGB，因为 MediaPipe 使用 RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    # 处理图像并检测手部
    results = hands.process(image_rgb)
    # 如果检测到手
    if results.multi_hand_landmarks:
        # 遍历每一只检测到的手
        for hand_landmarks in results.multi_hand_landmarks:
            # 手势识别
            gesture = recognize_gesture(hand_landmarks)
            # 在图像上绘制手部关节点和连接线
            mp_draw.draw_landmarks(
                image, 
                hand_landmarks, 
                mp_hands.HAND_CONNECTIONS,
                mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
            )
            # --- 互动功能：高亮显示食指尖 ---
            # 获取食指尖的坐标 (索引为 8)
            index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            # 获取图像尺寸以将归一化坐标转换为像素坐标
            h, w, c = image.shape
            cx, cy = int(index_finger_tip.x * w), int(index_finger_tip.y * h)
            # 在食指尖位置画一个蓝色实心圆
            cv2.circle(image, (cx, cy), 15, (255, 0, 0), cv2.FILLED)
            # 在食指尖旁边显示坐标信息
            cv2.putText(image, f'({cx}, {cy}) {gesture.name}', (cx + 20, cy), cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 255), 1)
    # 显示处理后的图像
    cv2.imshow('双手及十指实时追踪互动软件', image)
    # 按 'q' 键退出循环
    if cv2.waitKey(5) & 0xFF == ord('q'):
        break
        
    # 应用控制
    if results.multi_hand_landmarks:
        fist_count = 0
        for hand_landmarks in results.multi_hand_landmarks:
            gesture = recognize_gesture(hand_landmarks)
            if gesture == Gesture.FIVE:
                # 播放/暂停
                pass
            elif gesture == Gesture.OK:
                # 切换幻灯片
                pass
            elif gesture == Gesture.FIST:
                fist_count += 1
                # 重置画布和3D参数
                if 'canvas' in globals():
                    canvas.fill(0)
                global rotation, scale, translation
                rotation = [0, 0, 0]
                scale = 1.0
                translation = [0, 0]
        # 如果两只手都是 FIST 手势，则退出程序
        if fist_count >= 2:
            break
    except Exception as e:
        print(f"Error: {e}")
        break

# 释放摄像头资源并关闭所有 OpenCV 窗口
cap.release()
cv2.destroyAllWindows()

# 手势识别函数
def recognize_gesture(landmarks):
    # 计算手指弯曲角度
    angles = []
    for finger in [mp_hands.HandLandmark.INDEX_FINGER, mp_hands.HandLandmark.MIDDLE_FINGER, 
                  mp_hands.HandLandmark.RING_FINGER, mp_hands.HandLandmark.PINKY]:
        # 计算每根手指的弯曲角度
        angle = calculate_finger_angle(landmarks, finger)
        angles.append(angle)
    
    # 手势判断逻辑
    if all(angle > 160 for angle in angles):
        return Gesture.FIVE
    elif angles[0] < 90 and angles[1] > 160 and angles[2] > 160 and angles[3] > 160:
        return Gesture.OK
    elif angles[0] < 90 and angles[1] < 90 and angles[2] > 160 and angles[3] > 160:
        return Gesture.SCISSORS
    elif angles[0] < 90 and angles[1] < 90 and angles[2] < 90 and angles[3] < 90:
        return Gesture.FIST
    elif angles[0] < 90 and angles[1] > 160 and angles[2] > 160 and angles[3] < 90:
        return Gesture.PINCH
    else:
        return Gesture.UNKNOWN

def calculate_finger_angle(landmarks, finger):
    # 获取手指三个关键点
    tip = landmarks.landmark[finger.TIP]
    pip = landmarks.landmark[finger.PIP]
    mcp = landmarks.landmark[finger.MCP]
    
    # 计算向量
    vec1 = (pip.x - mcp.x, pip.y - mcp.y)
    vec2 = (tip.x - pip.x, tip.y - pip.y)
    
    # 计算角度
    dot = vec1[0]*vec2[0] + vec1[1]*vec2[1]
    det = vec1[0]*vec2[1] - vec1[1]*vec2[0]
    angle = math.degrees(math.atan2(det, dot))
    
    return abs(angle)

# 3D控制变量
rotation = [0, 0, 0]
scale = 1.0
translation = [0, 0]

def update_3d_controls(landmarks):
    global rotation, scale, translation
    
    # 获取手掌中心点
    palm_center = landmarks.landmark[mp_hands.HandLandmark.WRIST]
    
    # 旋转控制（使用拇指和食指距离）
    thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    
    # 计算距离
    dist = math.sqrt((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)
    
    # 更新控制参数
    rotation[0] = (palm_center.y - 0.5) * 180  # 俯仰
    rotation[1] = (palm_center.x - 0.5) * 180  # 偏航
    scale = 0.5 + dist * 2  # 缩放
    translation = [palm_center.x * 100 - 50, palm_center.y * 100 - 50]  # 平移