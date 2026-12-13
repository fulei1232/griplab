# GripLab ｜ 灵巧手抓取与触觉仿真

[三维项目站](https://fulei1232.github.io/griplab/) · [在线实验台](https://fulei1232.github.io/griplab/lab.html) · [复现包](https://fulei1232.github.io/griplab/GripLab-v1.0.zip) · [样机预算](https://fulei1232.github.io/griplab/#budget) · [24 秒视频](https://fulei1232.github.io/griplab/GripLab.mp4)

一只五指手用拇指和食指把 200 g 方盒抬起约 39.80 mm。一个更容易自己设计的双指平行四连杆机构完成同样的任务。两条路线均保留了模型、程序、原始信号与失败对照。所有位移和接触力均来自数值仿真。没有真实灵巧手或实物测力数据。

## 从一根连杆到触觉抓取

[16 周课程](https://fulei1232.github.io/griplab/course/) · [第 1 周](https://fulei1232.github.io/griplab/course/#week-1) · [F1 双节指动画](https://fulei1232.github.io/griplab/course/#lab) · [24 页讲义](https://fulei1232.github.io/griplab/GripLab-course.pdf) · [配套下载](https://fulei1232.github.io/griplab/#files)

按 48 次练习独立重画 P2，检查配合、运动与受力，再用 F1 两节指比较回弹刚度和触觉测区，按法向力方向设计可换位拇指座。最后回到 P2 做样机评审、装配、标定和误差分析。[课程源码与实验说明](course/README.md) 随仓库提供。课程 ZIP 已包含 v1.0 主工程，下载后无需再单独下载主包。F1 为独立教学仿真和无源布局，未做自由物体抓取或硬件验证。

## 第一次打开

1. 下载复现包，完整解压，在 Chrome 或 Edge 中打开 **打开实验台.html**。网页直接读取内嵌的位姿和曲线，无需联网、Python、ROS 或显卡计算环境。浏览器没有 WebGL 时可看 [演示视频](preview/GripLab.mp4)。
2. 从右上角选「五指手 · 改进抓取」，拖到 3 秒。看拇指与食指是否同时受力，方盒是否随手离开桌面。拖动模型改变视角，滚轮缩放，点击曲线定位时间。
3. 切换「双指 · 滑落」与「双指 · 提高目标力」。同一个 300 g 方盒在相同的摩擦条件下，只改变力目标，对比位移。
4. 在 [cad/base](cad/base) 打开 P2_open.step 和 P2_pinch.step。用 SolidWorks、FreeCAD 等查看零件关系。通过 [src/parts.py](src/parts.py) 修改尺寸并重新生成，STEP 没有原生 SolidWorks 特征树或装配配合。
5. 先运行一次 quick。看懂程序后再修改参数，最后复算有限元。网页回放预计算数据，求解器在本地 Python 中运行。

![抓取过程的法向力和竖直位移](results/traces.png)

## 运行方法

已在 Linux x86-64、Python 3.10、MuJoCo 3.2.3 验证。计算阶段不弹出三维窗口。首次安装依赖需联网，运行会重写对应结果，保留基准结果时请先复制项目。Windows 启动脚本和 MATLAB 对照脚本已附，未在这些环境中运行。

**Linux 或 macOS** 在工程目录打开终端。启动脚本优先使用 uv，否则使用本机 python3.10 和 venv。个别系统需要补充 OpenGL 运行库与中文字体。

```bash
sh reproduce.sh check
sh reproduce.sh quick
sh reproduce.sh custom --mass 300 --mu 0.4 --force 2.5
sh reproduce.sh custom --mass 300 --mu 0.4 --force 4.4145
sh reproduce.sh all
```

**Windows** 安装含 py 启动器的 Python 3.10，在解压目录中双击 reproduce.bat 运行快速复算。也可以在 PowerShell 中运行以下命令。

```powershell
.\reproduce.bat check
.\reproduce.bat quick
.\reproduce.bat custom --mass 300 --mu 0.40 --force 4.4145
.\reproduce.bat all
```

**已有 Python 环境** 可执行 `python -m pip install -r requirements.txt`，然后使用 `python run.py check` 等命令。下表中每个任务都能替换 check。

| 任务 | 会做什么 | 主要结果 |
|---|---|---|
| demo | 在浏览器打开离线实验台 | 打开实验台.html |
| check | 核对现有数据和随包交付的检查记录 | results/verification.json |
| quick | 五指对位改进版与双指的五个代表案例 | results/*.csv 和 *.npz |
| custom | 按输入条件运行基准双指夹具 | results/custom.csv、custom.json、models/custom.xml |
| five | 重算官方动作、文章近似、改进捏合、分区接触 | results/five_*.csv |
| sweep | 六进程扫描 145 个工况 | results/sweep.csv |
| fea | 从已有轨迹选取载荷，重算两种指体与弹性垫 | fea/*.vtu、*.inp、*.csv、summary.png |
| report | 更新图和离线实验台的九组回放 | 网页的静态说明按 v1.0 默认配置撰写 |
| all | 对位、感压区模型、五指与双指动力学、扫描、结构分析、验收、回放 | 主流程。沿用随包 CAD、厂商读数和 CCX 对照数据 |
| cad | 用独立的 CadQuery 环境重建三个装配目录 | cad 目录内 STEP、STL、DXF、BOM、checks.json |
| ts | 用独立 Python 3.8 进程重跑插件 | results/five_*_TS.csv |
| ccx | 调用已安装的独立 CalculiX 求解器复核两个输入文件 | fea/ccx_check.csv |

可选环境使用 `sh reproduce.sh cad` 或 `sh reproduce.sh ts`，Windows 换成对应批处理。cad 使用 Python 3.10 与 cad/requirements.txt，ts 使用 CPython 3.8 与 hand/requirements.txt。两者与主流程隔离。**只有明确运行 ts** 才会从 DexRobot 的指定提交获取原生库，核验 [SHA-256](hand/vendor_hashes.json) 后加载。上游只提供 Linux 和 Windows 的模块，本次在 Linux x86-64 上测试。CCX 需另装并加入 PATH，或设置环境变量 CCX 指向可执行文件。若要全部重算，可依次运行 cad、ts、all、ccx、check。改过几何或载荷后，请先用 quick、sweep、fea、ccx 分项复算再核对。check 针对默认案例。

custom 的参数范围为质量 10～600 g，摩擦系数 0.1～2，单侧力目标 0.2～6 N，初始横向偏心 ±5 mm。参数是探索范围，不保证抓取成功。custom 只写自己的结果文件，重复运行会更新这些文件，不会改动九组标准回放。

## 复现边界

模型来自 [DexRobot/dexrobot_mujoco](https://github.com/DexRobot/dexrobot_mujoco/tree/9ab142309aa2392d6923601064d3de8c58ba5ee3)，原文是 [《基于MuJoCo接触模型的灵巧手触觉仿真》](https://mp.weixin.qq.com/s/usHWI0n82siMNn_tJ0aKtA)。工程重写了无 ROS 的控制、记录与分析程序。详情见 [源文件与许可](NOTICE.md)。

| 文件前缀 | 实验设置 | 本次仿真观察 |
|---|---|---|
| five_demo | 公开示例的 30 g、60 mm 方盒和时间编排，等效台面替换室内布景 | 末态横移约 66 mm，未稳定夹持。另用原始完整场景交叉核对动作 |
| five_article | 按文章换用 200 g、50 mm 方盒，指腹中点初始对位，按指级合力反馈增量，基座微抬 2 mm | 有瞬态冲击，未重合图 5。初始位置、反馈增益与具体时序是重建值 |
| five_aligned | 逆运动学对齐两指的碰撞体，调整接触参数，扩大感知区，原生 touch 闭环，抬升 40 mm | 保持段平均抬升 39.80 mm，两侧法向力约 2.50 N，随后放回 |
| five_pads | 分别启用拇指、食指的七个感压区，关闭对应末节胶囊，避免重复接触 | 平均抬升 39.73 mm。插件局部法向力均值约 2.39 N 和 2.54 N |

每个指腹原本有一个原生触觉区域与一个 11 维用户传感器。原始简化模型的七个感压体不参与碰撞，本次插件记录的法向力为零。对照文件均保留。分区版把碰撞转移到七个子体后，原来附在末节父体的 touch 也可能为零。此版用对应接触点的法向力之和做控制，插件只承担独立读出，不能将接口数值等同于实物标定。注册插件的实验与常规动力学分进程运行。

五指 20 个关节、6 个基座自由度，仿真步长 1 ms。改进版还改变了摩擦系数、接触柔度、关节附加惯量、闭环增益和运动时序，详见 [five.py](src/five.py)。这组对照不用于归因单个因素。方盒通过接触和摩擦运动，未绑定到手指，没有强制写入抬升轨迹。

## 双指夹具的原理

基准版每侧两根等长杆构成平行四边形，每根杆在实物构型中使用前后两块板。内侧杆主动，外侧随动，末端由闭环约束保持平行。基座模拟升降轴。两侧共有 8 块连杆、8 根销轴。规划参数以 mm 为单位，MuJoCo 内部用 SI 制。

- 张开间距为 2X − W − 2P。代入半跨距 X = 45、指体厚度 W = 8、指腹厚度 P = 4，得到 74 mm。
- 连杆长度 L = 50 mm，夹持边长 A = 50 mm 方盒时，理论角度为 asin[(74 − A)/(2L)]，约 13.89°。指端同步上移 L(1 − cos θ)，约 1.46 mm。可在 [kinematics.m](kinematics.m) 中对照。
- 对称静态夹持的单侧法向力下限为 mg/(2μ)。200 g、μ = 0.8 时约为 1.23 N。300 g、μ = 0.4 时约为 3.68 N。后一个案例取 1.2 倍得到 4.4145 N。真实装置还受加速度、压力上限、摩擦变化及传动间隙影响。
- 立方体与两指、台面可以发生真实接触。双指模型过滤机构内部自碰撞，销轴与电机用于几何说明，惯量按简化几何近似。力控制采用一阶滤波和限幅积分修正目标角。升起期间持续丢失一侧触觉，进入主动松开逻辑。

**如何判断抓取成功**　双指保持窗口取 2.80～3.55 s，两侧读数都超过 0.1 N，方盒最低抬升达到目标行程的 90%，窗口内竖直波动小于 1 mm，台面及其他接触支撑小于 0.001 N。松开后方盒回到初始高度 ±0.5 mm，双指触觉低于 0.01 N。闭环基准版支撑力核对约为 1.962 N，0.5 ms 与 1 ms 步长的平均高度相差约 0.002 mm。

[145 个仿真工况](results/sweep.csv) 包括 108 个载荷对照、8 个偏心、27 个结构组合和 2 个时间步对照。36 个相同载荷组合中，恒定 2.5 N、固定角度、按载荷设定目标力分别通过 24、32、33 个。第三种策略已知质量及摩擦系数，目标上下限为 2.5 N 和 5 N。固定角度版施力更大，基准保持力约 3.90 N。通过次数不反映物体损伤风险。

## 机械设计与结构结果

| 项目 | 基准版 | 轻量版 |
|---|---:|---:|
| 连杆孔距 / 指体厚 / 指腹厚，mm | 50 / 8 / 4 | 42 / 6 / 3 |
| 结构估算质量，g，不含驱动器 | 242.14 | 225.22 |
| 夹持 200 g 时的单侧驱动峰值，N·m | 0.141 | 0.121 |
| 平均抬升，mm | 39.964 | 39.964 |
| 铝指体自由端平均横向位移，μm | 1.41 | 3.34 |
| 铝件单元中心最大等效应力，MPa | 0.406 | 0.681 |
| 局部固支模型一阶频率，Hz | 2168 | 1691 |

轻量方案取自通过的 27 个结构候选中可变件质量最小的组合。全装配共 39 个实体，包括两个驱动器占位。重新读入 STEP 后，张开与夹持两姿态未检出体积干涉。未做全行程公差分析。建议首先用基准版，较小的位移更利于安装感压片。

![有限元分析](fea/summary.png)

- [弹性分析](src/elastic.py) 选取左指估计根部弯矩最大的时刻，把同一时刻的法向与切向载荷均布到指腹表面。只取 52 mm 指体和粘接垫，上端固支。铝合金假设 E = 69 GPa、ν = 0.33，垫材假设 E = 5 MPa、ν = 0.45。八节点六面体、全积分、小应变线弹性。按 N、mm、s、吨计量。
- [网格对照](fea/convergence.csv) 显示，基准指体自由端位移在最后两档间变化约 1.4%，金属峰值应力变化约 10%。峰值尚有网格依赖，局部模态不代表整机。独立 CalculiX 2.17 求解 [base.inp](fea/base.inp) 和 [light.inp](fea/light.inp) 后，节点位移相对 L2 差异均低于 0.000002。[核验记录](fea/ccx_check.csv) 仅说明同一模型的数值一致性。VTU 文件可在 ParaView 查看。
- [指腹接触](src/pad_contact.py) 单独求解刚性背衬上弹性垫与平面或半径 45 mm 圆柱压头的无摩擦、单边接触。载荷取自保持段，计算得到基准版接触面积约 504 和 82 mm²，节点压力峰值约 6.59 和 71.45 kPa。窄接触带对网格敏感。此模型只比较压头形状，未与多体模型双向耦合。

## 做实物的费用与缺口

按国内小批量外协塑料打印和自行装配估算。两只舵机、两片感压片、总线板、采集主控、电源、打印件、五金和返工余量合计 **596～881 元**。加电动升降再预留 200～500 元。以 [预算 CSV](budget.csv) 和 [在线计算器](https://fulei1232.github.io/griplab/#budget) 为准。参考商品为 [ST3215](https://mall.dfrobot.com.cn/goods-4173.html)、[SEN0616](https://mall.dfrobot.com.cn/goods-4015.html)、[串行总线驱动板](https://mall.dfrobot.com.cn/category-224-0-0-0-0-15-sort_order-DESC-1.html)。其余为预估，未询厂报价。不含工时、电脑、机床、商用五指手与多维触觉阵列。

1. 电机初选看输出端连续力矩、角速度和热负荷。基准例每侧约 0.14 N·m，重载改进例约 0.24 N·m，失去接触后的张开转速约 11.7 rpm。若暂按两倍力矩留量筛选，可先查约 0.48 N·m 以上的输出能力，后续以实际占空比和传动效率复核。堵转力矩不等于连续能力。
2. 参考舵机外形 45.2 × 24.7 × 35 mm，超过原 28 × 26 × 25 mm 占位。[servo_space](cad/servo_space) 仅替换为更大包络，按居中假设检查空间。电机轴偏心、舵盘、支架、轴承、止退、限位和线束尚未定型。标为 motor_space 的实体不用于打印。
3. 薄膜传感器可以先做接触检测和粗略测力。需设计压头与走线，组装后标定非线性、迟滞和零漂。单点测力不能复现他山的 11 维感知。塑料件需按实际材料与打印方向重新校核。这里未包含硬件固件、完整加工图或实物承载认证。

## 数据速查

- 五指 CSV 的 net 为手指对盒子的矢量合力模，touch 是原生区域读数，n 是接触点法向力的标量和。dx、dy、dz 相对方盒初始位置。TS 文件按五指顺序保存接近量、法向力、切向力、方向角（度）、七个模拟电容通道，最后附局部力矢量。厂商数据每 5 ms 记录一次。
- 双指 CSV 的 L_N、R_N 为触觉读数，L_up_N、R_up_N 为两指对物体的竖向力。stage_mm 是基座高度变化，lift_mm 是方盒中心高度变化。两者不能混用。qpos 在 NPZ 中每 10 ms 保存，网页取 50 帧/秒，曲线为 200 Hz。检查冲击峰值以原始 CSV 为准。
- [验收结果](results/verification.json) 和 [控制程序](src/twin.py) 可直接对照。在线页面是独立的展示层，GitHub 仓库 docs 中保存其源码。
