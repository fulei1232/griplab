# GripLab 课程 ｜ 从一根连杆到触觉抓取

[在线课程](https://fulei1232.github.io/griplab/course/) · [学习日程](https://fulei1232.github.io/griplab/course/#plan) · [A4 讲义](https://fulei1232.github.io/griplab/GripLab-course.pdf) · [含主工程的课程包](https://fulei1232.github.io/griplab/GripLab-course.zip)

建议先用纸笔完成第 1 周。先按重画图独立建模，最后才用参考 STEP 检查。PDF 第 2 页是目录，第 4 至 5 页是重画图，第 6 至 7 页是运行和装配卡，第 8 至 23 页是每周任务。每周 3 次，每次约 2 小时。等打印时可先做第 6 至 11 周。

下载课程包后**全部解压**。在最外层打开「打开课程.html」。课程首页和 F1 动画可离线使用。日期和进度随浏览器、文件路径而变，浏览器可能限制本地存储。可随时在课表导出 CSV。纸质学习可直接用 records/plan.csv。网站和仓库用同一套内容。

| 目录 | 如何使用 |
|---|---|
| GripLab | 课程包中原 v1.0 工程，进入这个文件夹可运行 reproduce.sh 或 reproduce.bat，打开「打开实验台.html」看 P2 和五指。克隆 GitHub 时主工程就在仓库根目录 |
| course/patterns | 先参考重画图。bar_50、bar_44、bar_32 都是宽 11 的变型练习。pin_fit 测孔，pitch_check 配杆。F1_near 和 F1_far 宽 8，与指节仿真接触直径一致。全部长度按 mm |
| course/labs | F1 平面单指、对置初选、P2 数据判据和标定脚本。基准 CSV、XML、网页回放数据在 reference |
| course/records | 课表、孔轴试配、装配、回程、标定、试验和仿真差异记录。另存后填写。synthetic.csv 仅供演练，禁止用作实测或硬件参数 |
| course/web | 生成课程页面的中文任务、矢量图、脚本与样式。仅修改网站才需要 |

## 本地复算

以下命令在 course 目录执行，使用 Python 3.10。依赖版本与主工程数值环境兼容。电脑上若已有主工程环境，可以直接指定相应解释器，使用主工程的 .venv-env，不能用 .venv-cad。

```sh
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python labs/verify.py --rerun
.venv/bin/python labs/finger.py --k2 0.080 --r2 4 --load 12
.venv/bin/python labs/opposition.py
.venv/bin/python labs/p2_report.py
.venv/bin/python labs/calibrate.py records/synthetic.csv
```

Windows 首行用 `py -3.10 -m venv .venv`。把后续的 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe`。在 Linux x86-64 复算通过，未在 Windows 联调。

- F1 的 --k2 是第二关节转动刚度，单位 N·m/rad。--r2 是远节等效力臂，单位 mm。--load 是输入上限，单位 N。带参数的结果写入 labs/my_run，再次运行会覆盖。无参数会重建 labs/reference 的七个算例。每帧时间步 0.5 ms，每 10 步记一帧，每 4 帧取一帧用于动画。CSV 里的 tip 是指尖圆心。保持窗取 1.70 ≤ t < 2.00 秒。
- round / both / stiff 为 0.060 / 0.090 / 0.130 三档。free 无物体，flat 换方块，short 将力臂从 4 减为 2 mm，blind 仅缩短测区。near 和 far 分别对应近节与远节。touch 是测区法向合力，contact 从指节和固定物体之间的接触点独立汇总。静态目标、无重力、单指无腱摩擦，不能据此宣称能抓起物体。
- opposition.py 从四种固定圆柱轨迹计算法向合成方向角。转动方向从 +X 指向 +Z。档位 15°、40°、55° 是课程设计。F1_pose 三套装配共用几何相切姿态，仅改变拇指位置。板面 CAD XY 对应仿真 XZ。演示支座不参与求解。需要自己设计支承、轴向定位、防脱、复位、传动以及控制。
- p2_report.py 使用标准库读取 P2 的五组仿真日志。无参数会自动找工程。也可传入单个完整 CSV 路径。对照 labs/reference/p2_report.csv，判断哪一项先未通过。判据针对标准 40 mm 行程。
- calibrate.py 读取另存的 calibration.csv。sensor 是通道，split 取 fit 或 test，direction 取 up 或 down，mass_g 为已知质量，raw 是采集原值。同一级至少各有一条上行和下行，至少四级拟合，另备独立检验点。检查 out_of_range，数值大于零时误差只覆盖量程内样本。模板的最大值不代表器件可用量程。重新装压头后需要重新标定。

## 可选 CAD 重建

在主工程运行 cad 可创建独立 CadQuery 2.6.1 环境。若只重建课内样件，可在 course 目录单独执行以下命令，先备份 patterns。正常学习无需执行这一节。

```sh
python3.10 -m venv .venv-cad
.venv-cad/bin/python -m pip install cadquery==2.6.1 numpy==2.2.6
.venv-cad/bin/python labs/tools_cad.py
.venv-cad/bin/python labs/layout_cad.py
```

三套装配共用相切姿态，逐对检查实体体积相交，再读回 STEP 计数。静态检查只针对理想尺寸，无公差、磨损或全行程保证。P2 电机模型只有包络。课程没有真机固件，没有完成加工、装机或力传感器实测。预算与仿真不能替代实际选型和设备安全评审。

## 参考设计与来源

[课程设计取舍](https://fulei1232.github.io/griplab/course/#sources) 链接各项目原始资料。[Yale T42](https://www.eng.yale.edu/grablab/openhand/model_t42.html) 与 [M2](https://www.eng.yale.edu/grablab/openhand/model_m2.html) 启发了欠驱动、可换拇指实验。[AmazingHand](https://github.com/pollen-robotics/AmazingHand) 用于比较连杆装配，[ORCA](https://srl.ethz.ch/platforms/srh/orcahand.html) 用于理解腱张紧与标定，[LEAP Hand](https://v2-adv.leaphand.com/assembly) 用于讨论左右装配与接口。五指工程的引用和许可单列在主工程 NOTICE.md 中。

维护网页时在 Git 仓库内的 course 目录运行 `python web/build.py`，按需用 `python web/icon.py` 刷新首页动画。浏览器以 A4、100% 缩放、开启背景、关闭默认页眉页脚打印 docs/course/index.html。更新讲义后运行 `python web/package.py`，保留主工程 v1.0 下载文件不变。
