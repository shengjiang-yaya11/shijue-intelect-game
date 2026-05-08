class VisionShootingGame {
    constructor() {
        this.video = document.getElementById('videoElement');
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.startScreen = document.getElementById('startScreen');
        this.scoreBoard = document.getElementById('scoreBoard');
        this.gestureStatus = document.getElementById('gestureStatus');
        this.scoreElement = document.getElementById('score');
        this.levelElement = document.getElementById('level');
        this.gestureTextElement = document.getElementById('gestureText');

        this.score = 0;
        this.level = 1;
        this.gameActive = false;
        this.targets = [];
        this.particles = [];
        this.handLandmarks = null;
        this.lastShootTime = 0;
        this.shootCooldown = 300; // 射击冷却时间（毫秒）

        // 靶子类型配置
        this.targetTypes = {
            wood: {
                class: 'wood-target',
                points: 0,
                color: '#8B4513',
                probability: 0.3,
                size: 60,
                description: '木头靶子 (0分)'
            },
            swan: {
                class: 'swan-target',
                points: -10,
                color: '#FFB6C1',
                probability: 0.2,
                size: 50,
                description: '小天鹅 (-10分)'
            },
            red: {
                class: 'red-target',
                points: 10,
                color: '#FF0000',
                probability: 0.4,
                size: 45,
                description: '红色靶子 (+10分)'
            },
            rare: {
                class: 'rare-target',
                points: 20,
                color: '#FFD700',
                probability: 0.05, // 5%概率出现，大约20个出一个
                size: 35,
                description: '稀缺靶子 (+20分)'
            },
            blindbox: {
                class: 'blindbox-target',
                points: 0, // 随机分数
                color: '#9370DB',
                probability: 0.05,
                size: 40,
                description: '盲盒 (随机)'
            }
        };

        this.init();
    }

    async init() {
        // 设置Canvas尺寸
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());

        // 初始化MediaPipe Hands
        await this.setupHandTracking();

        // 开始游戏循环
        this.gameLoop();
    }

    resizeCanvas() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    async setupHandTracking() {
        const hands = new Hands({
            locateFile: (file) => {
                return `https://cdn.jsdelivr.net/npm/@mediapipe/hands@0.4.1646424915/${file}`;
            }
        });

        hands.setOptions({
            maxNumHands: 1,
            modelComplexity: 1,
            minDetectionConfidence: 0.5,
            minTrackingConfidence: 0.5
        });

        hands.onResults((results) => {
            this.handLandmarks = results.multiHandLandmarks;
            this.processHandGestures();
        });

        // 设置摄像头
        const camera = new Camera(this.video, {
            onFrame: async () => {
                await hands.send({image: this.video});
            },
            width: 1280,
            height: 720
        });
        camera.start();
    }

    processHandGestures() {
        if (!this.handLandmarks || this.handLandmarks.length === 0) {
            this.gestureTextElement.textContent = '未检测到手势';
            return;
        }

        const landmarks = this.handLandmarks[0];
        const gesture = this.detectGesture(landmarks);

        this.gestureTextElement.textContent = gesture.description;

        // 游戏进入检测
        if (!this.gameActive && gesture.type === 'game_start') {
            this.startGame();
        }

        // 射击检测
        if (this.gameActive && gesture.type === 'shoot') {
            this.shoot(gesture.position);
        }

        // 绘制手部指示器
        if (this.gameActive) {
            this.drawHandIndicator(gesture.position);
        }
    }

    detectGesture(landmarks) {
        // 手指关键点索引
        const thumb_tip = landmarks[4];
        const thumb_ip = landmarks[3];
        const index_tip = landmarks[8];
        const index_pip = landmarks[6];
        const middle_tip = landmarks[12];
        const middle_pip = landmarks[10];
        const ring_tip = landmarks[16];
        const ring_pip = landmarks[14];
        const pinky_tip = landmarks[20];
        const pinky_pip = landmarks[18];

        // 判断手指是否伸直
        const thumb_up = thumb_tip.y < thumb_ip.y;
        const index_up = index_tip.y < index_pip.y;
        const middle_up = middle_tip.y < middle_pip.y;
        const ring_up = ring_tip.y < ring_pip.y;
        const pinky_up = pinky_tip.y < pinky_pip.y;

        // 获取食指位置（用于射击定位）
        const position = {
            x: (1 - index_tip.x) * this.canvas.width, // 镜像翻转
            y: index_tip.y * this.canvas.height
        };

        // 检测手势类型
        if (index_up && thumb_up && !middle_up && !ring_up && !pinky_up) {
            return {
                type: 'game_start',
                description: '✌️ 游戏开始手势',
                position: position
            };
        }

        if (index_up && !thumb_up && !middle_up && !ring_up && !pinky_up) {
            return {
                type: 'shoot',
                description: '👆 射击手势',
                position: position
            };
        }

        return {
            type: 'neutral',
            description: '👋 中性手势',
            position: position
        };
    }

    startGame() {
        this.gameActive = true;
        this.score = 0;
        this.level = 1;
        this.targets = [];
        this.particles = [];

        this.startScreen.style.display = 'none';
        this.scoreBoard.style.display = 'block';
        this.gestureStatus.style.display = 'block';

        this.updateScore();
        this.spawnTargets();
    }

    spawnTargets() {
        if (!this.gameActive) return;

        // 根据等级调整生成频率
        const spawnDelay = Math.max(1000, 3000 - (this.level - 1) * 200);

        this.targets.forEach(target => {
            if (!target.element.parentNode) {
                this.targets.splice(this.targets.indexOf(target), 1);
            }
        });

        // 限制最大靶子数量
        if (this.targets.length < 5 + this.level) {
            this.createTarget();
        }

        setTimeout(() => this.spawnTargets(), spawnDelay);
    }

    createTarget() {
        // 根据概率选择靶子类型
        const random = Math.random();
        let accumulatedProbability = 0;
        let selectedType = null;

        for (const [type, config] of Object.entries(this.targetTypes)) {
            accumulatedProbability += config.probability;
            if (random <= accumulatedProbability) {
                selectedType = type;
                break;
            }
        }

        if (!selectedType) {
            selectedType = 'red'; // 默认类型
        }

        const targetConfig = this.targetTypes[selectedType];
        const target = document.createElement('div');
        target.className = `target ${targetConfig.class}`;

        // 随机位置（避免边缘）
        const margin = 100;
        const x = margin + Math.random() * (window.innerWidth - margin * 2);
        const y = margin + Math.random() * (window.innerHeight - margin * 2);

        target.style.left = `${x}px`;
        target.style.top = `${y}px`;
        target.style.width = `${targetConfig.size}px`;
        target.style.height = `${targetConfig.size}px`;

        document.getElementById('gameContainer').appendChild(target);

        // 移动靶子
        const speedX = (Math.random() - 0.5) * 2 * (1 + this.level * 0.2);
        const speedY = (Math.random() - 0.5) * 2 * (1 + this.level * 0.2);

        const targetObj = {
            element: target,
            x: x,
            y: y,
            size: targetConfig.size,
            speedX: speedX,
            speedY: speedY,
            type: selectedType,
            config: targetConfig
        };

        this.targets.push(targetObj);
        this.moveTarget(targetObj);
    }

    moveTarget(target) {
        const moveInterval = setInterval(() => {
            if (!this.gameActive || !target.element.parentNode) {
                clearInterval(moveInterval);
                return;
            }

            target.x += target.speedX;
            target.y += target.speedY;

            // 边界反弹
            if (target.x <= 0 || target.x >= window.innerWidth - target.size) {
                target.speedX = -target.speedX;
            }
            if (target.y <= 0 || target.y >= window.innerHeight - target.size) {
                target.speedY = -target.speedY;
            }

            target.element.style.left = `${target.x}px`;
            target.element.style.top = `${target.y}px`;
        }, 16); // 约60fps
    }

    shoot(position) {
        const now = Date.now();
        if (now - this.lastShootTime < this.shootCooldown) {
            return;
        }
        this.lastShootTime = now;

        // 检测碰撞
        for (let i = this.targets.length - 1; i >= 0; i--) {
            const target = this.targets[i];
            const distance = Math.sqrt(
                Math.pow(position.x - (target.x + target.size/2), 2) +
                Math.pow(position.y - (target.y + target.size/2), 2)
            );

            if (distance <= target.size/2 + 10) { // 命中判定
                this.hitTarget(target, position);
                break;
            }
        }

        // 显示射击效果
        this.createShootEffect(position);
    }

    hitTarget(target, shootPosition) {
        let points = target.config.points;

        // 盲盒随机分数
        if (target.type === 'blindbox') {
            const outcomes = [-20, -10, 0, 10, 20, 30];
            points = outcomes[Math.floor(Math.random() * outcomes.length)];
        }

        this.score += points;
        this.updateScore();

        // 创建命中效果
        this.createHitEffect(target, points);

        // 移除靶子
        target.element.remove();
        this.targets.splice(this.targets.indexOf(target), 1);

        // 升级检测
        if (this.score >= this.level * 50) {
            this.level++;
            this.levelElement.textContent = this.level;
        }
    }

    createHitEffect(target, points) {
        const effect = document.createElement('div');
        effect.className = 'hit-effect';
        effect.style.left = `${target.x}px`;
        effect.style.top = `${target.y}px`;
        effect.style.width = `${target.size}px`;
        effect.style.height = `${target.size}px`;
        effect.style.background = points >= 0 ?
            'radial-gradient(circle, rgba(255,215,0,0.8), transparent)' :
            'radial-gradient(circle, rgba(255,0,0,0.8), transparent)';

        document.getElementById('gameContainer').appendChild(effect);

        // 分数弹出
        const popup = document.createElement('div');
        popup.className = 'score-popup';
        popup.style.left = `${target.x + target.size/2}px`;
        popup.style.top = `${target.y}px`;
        popup.textContent = points >= 0 ? `+${points}` : `${points}`;
        popup.style.color = points >= 0 ? '#FFD700' : '#FF6B6B';

        document.getElementById('gameContainer').appendChild(popup);

        setTimeout(() => {
            effect.remove();
            popup.remove();
        }, 1500);
    }

    createShootEffect(position) {
        const effect = document.createElement('div');
        effect.className = 'hit-effect';
        effect.style.left = `${position.x - 10}px`;
        effect.style.top = `${position.y - 10}px`;
        effect.style.width = '20px';
        effect.style.height = '20px';
        effect.style.background = 'radial-gradient(circle, rgba(255,255,255,0.9), transparent)';
        effect.style.border = '2px solid white';

        document.getElementById('gameContainer').appendChild(effect);
        setTimeout(() => effect.remove(), 500);
    }

    drawHandIndicator(position) {
        // 在Canvas上绘制手部指示器
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        if (position) {
            // 绘制准星
            this.ctx.strokeStyle = '#00FF00';
            this.ctx.lineWidth = 2;
            this.ctx.beginPath();
            this.ctx.arc(position.x, position.y, 20, 0, Math.PI * 2);
            this.ctx.stroke();

            // 绘制十字线
            this.ctx.beginPath();
            this.ctx.moveTo(position.x - 15, position.y);
            this.ctx.lineTo(position.x + 15, position.y);
            this.ctx.moveTo(position.x, position.y - 15);
            this.ctx.lineTo(position.x, position.y + 15);
            this.ctx.stroke();
        }
    }

    updateScore() {
        this.scoreElement.textContent = this.score;
        this.levelElement.textContent = this.level;
    }

    gameLoop() {
        requestAnimationFrame(() => this.gameLoop());
    }
}

// 启动游戏
window.addEventListener('load', () => {
    new VisionShootingGame();
});