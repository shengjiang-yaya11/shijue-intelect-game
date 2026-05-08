	import cv2
	import mediapipe as mp
	import numpy as np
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
	# 初始化摄像头，0 通常代表默认的内置摄像头
	cap = cv2.VideoCapture(0)
	if not cap.isOpened():
	    print("Error: 无法访问摄像头。")
	    exit()
	while cap.isOpened():
	    # 读取摄像头的一帧图像
	    success, image = cap.read()
	    if not success:
	        print("Warning: 忽略空的摄像头帧。")
	        continue
	    # 为了更自然的交互体验，水平翻转图像
	    image = cv2.flip(image, 1)
	    # 将图像的 BGR 颜色空间转换为 RGB，因为 MediaPipe 使用 RGB
	    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
	    # 处理图像并检测手部
	    results = hands.process(image_rgb)
	    # 如果检测到手
	    if results.multi_hand_landmarks:
	        # 遍历每一只检测到的手
	        for hand_landmarks in results.multi_hand_landmarks:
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
	            cv2.putText(image, f'({cx}, {cy})', (cx + 20, cy), cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 255), 1)
	    # 显示处理后的图像
	    cv2.imshow('双手及十指实时追踪互动软件', image)
	    # 按 'q' 键退出循环
	    if cv2.waitKey(5) & 0xFF == ord('q'):
	        break
	# 释放摄像头资源并关闭所有 OpenCV 窗口
	cap.release()
	cv2.destroyAllWindows()