from figures import *
root='https://fulei1232.github.io/griplab/'
def a(h,s):
    return f'<a href="{h}">{s} ↗</a>'
def group(rows):
    return ''.join(f'<div class="row"><b>{x}</b><p>{y}</p></div>' for x,y in rows)
refs=[
('Yale OpenHand · T42','https://www.eng.yale.edu/grablab/openhand/model_t42.html','两只欠驱动手指各有独立执行器，可选择不同关节形式。第 9 周先拆出单指，比较刚性铰链加弹簧与柔性铰链。优先做前者，方便单独改回弹刚度。'),
('Yale OpenHand · M2','https://www.eng.yale.edu/grablab/openhand/model_m2.html','模块化拇指配合腱驱食指，拇指可有不同被动顺应性。第 11 周先把拇指方向做成三档。后续可在角度不变时换垫片硬度，避免同时改动两个因素。'),
('Pollen Robotics · AmazingHand','https://github.com/pollen-robotics/AmazingHand','并联杆系驱动屈伸和侧摆，制造与装配偏差影响杆长调整。第 5 周借用配杆思路，做双柱检具和成对编号。P2 保留单侧单自由度，先学会定位误差。'),
('ETH Zürich · ORCA v1','https://srl.ethz.ch/platforms/srh/orcahand.html','腱驱动、触觉、张紧和校准相互影响。第 9 周加回程表，第 13、14 周分别处理每个通道的标定与机械零位。理想腱模型不能直接预报绳的松紧。'),
('LEAP Hand V2 Advanced','https://v2-adv.leaphand.com/assembly','装配时区分左右关节、配合试装、拇指位置与腱路。第 11、12 周用方向标记、两销换位和断电分步装配，给销的拆装和线缆留出空间。')]
sources=group([(a(u,n),d) for n,u,d in refs])+'''<div class="note"><b>把参考项目变成自己的设计题</b><p>上面五项是借鉴来源。课堂的尺寸、三档角度、孔距规和 F1 算例由 GripLab 独立设定。没有移植整手图纸，也没有继承原项目的抓力、速度或寿命指标。</p></div>'''
draw1=f'''<h3>A　连杆怎么标尺寸</h3>{first()}<p>单位 mm。L 是两孔中心距，外轮廓由两段相切直线和两个半圆组成。先画 50，再试 44、32。孔和外圆同心，图上总长取 L + 11。打印缩放后以数字为准。</p>
<h3>B　横梁和右指怎样对齐</h3>{second()}<p>横梁总深 18、高 14。横梁中心离桌 119，右内孔离对称面 45。右指头部 30 × 18 × 14，指身 8 × 18 × 52，垫片 4 × 18 × 28。全部定位尺寸与左右方向见第 3 周。</p>
<div class="note">重画卡用于练习建模。制造前另补材料、配合、加工公差、表面要求和装配接口。</div>
<div class="demo screen" id="p2"><b>预测首次接触角</b>{kinematics()}<label>从竖直向内转动 <output id="angle">13.89°</output><input id="angleInput" aria-label="P2 角度" type="range" min="0" max="20" step=".001" value="13.887"></label><p id="before"></p></div>'''
draw2=f'''{layout()}<p>正视图，尺寸单位 mm。纸面向右为 +X，向上为 +Z，CAD 文件用 XY 表示这两个方向。两个指节的中心线与半径 20 的偏置圆相切，外表面正好贴住 Ø32 圆柱。图中朝右上方的浅色块是可换位的被动拇指座。</p>
<h3>把刚度、受力和支座连起来</h3>
<table><thead><tr><th>算例 / k₂</th><th>近节 N</th><th>远节 N</th><th>合成方向</th><th>选位</th></tr></thead><tbody>
<tr><td>round / 0.060</td><td>0</td><td>1.314</td><td>54.01°</td><td>55°</td></tr>
<tr><td>both / 0.090</td><td>0.368</td><td>0.843</td><td>39.23°</td><td>40°</td></tr>
<tr><td>stiff / 0.130</td><td>1.315</td><td>0</td><td>19.72°</td><td>15°</td></tr></tbody></table>
<p>在 1.70 到 2.00 秒的保持段，先把各节作用于圆柱的法向力按 X、Z 分解，每帧相加，再取均值求方向。角度从 +X 向 +Z 增大。k₂ 单位 N·m/rad。忽略切向力与力矩，仅用于筛选几何布局。</p>
<h3>怎样看三份 STEP</h3><p>三档共用双节相切几何姿态，q₁ ≈ 19.72°，q₂ ≈ 27.87°。每份 11 个实体。固定圆柱、换销、移动支座，观察软垫法线方向。圆柱留在板上定位，拆掉圆柱后两个指节可能扫到支座，先在 CAD 中扫角检查。</p><div class="note">只做无源布局验证。层间垫片、销端防脱、弹性回位、导向和驱动都需另行设计。静态无体积重叠不代表全行程可用。</div>'''
commands='''<p>课程包解压后有两个并列目录。下列命令在各自目录打开终端执行。先保留原包，另存工作副本。第一次安装依赖需要联网。未装 Python 时先看离线回放、CSV 和 STEP。</p>
<h3>01　主工程 GripLab 目录</h3>
<pre>sh reproduce.sh check
sh reproduce.sh quick
sh reproduce.sh custom --mass 300 --mu 0.4 --force 2.5
sh reproduce.sh custom --mass 300 --mu 0.4 --force 4.4145
sh reproduce.sh fea</pre>
<p>每次 custom 都会覆盖 results/custom.csv 和 custom.json，下一次前请另存。Windows 将每行的 <code>sh reproduce.sh</code> 换成 <code>.\\reproduce.bat</code>，使用含 py 启动器的 Python 3.10。Linux 和 macOS 用 uv 或 python3.10。五指重算用 five，扫描用 sweep。</p>
<h3>02　指节实验 course 目录</h3>
<pre>python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python labs/verify.py --rerun
.venv/bin/python labs/finger.py --k2 0.080 --r2 4 --load 12
.venv/bin/python labs/opposition.py
.venv/bin/python labs/calibrate.py records/synthetic.csv</pre>
<p>Windows 首行用 <code>py -3.10 -m venv .venv</code>，之后把 <code>.venv/bin/python</code> 换成 <code>.\\.venv\\Scripts\\python.exe</code>。课程模型在 Linux x86-64、Python 3.10、MuJoCo 3.2.3 下核验。Windows 命令仅供参考。</p>
<h3>03　认准输出位置</h3>
<p>verify 用七组 CSV 验证本机重算。finger 带参数写入 labs/my_run，重复调用前先改名保存。无参数会重建 labs/reference。opposition 读取基准圆柱数据。回放内嵌基准数据，不随你本机的 CSV 更新。CAD 重建需独立 CadQuery 环境，详见 course/README.md。</p>
<div class="note">找不到文件先核对当前目录。缺包先核对解释器路径。看 P2 与 F1 无需安装 ROS 或第三方触觉插件。所有脚本只面向本地文件与数值实验，不向真机发指令。</div>'''
assembly='''<p>以下为样机评审清单。每项填写证据文件、责任人和日期。任何一项没通过，回到对应的设计或断电检查步骤。没有匹配的硬件、控制程序和防护时，只完成图纸和离线试验。</p>'''+group([
('01　预算与接口','P2 原估价约 596 至 881 元，含电动升降约 796 至 1381 元。按实际 BOM 另核工具、防护、电源、改件和 F1 费用。确认电机孔位、输出轴中心、支承、传扭、防脱、线缆出口及拆卸空间。'),
('02　先断能再装配','固定横梁 → 单侧内杆 → 指体 → 外杆闭环 → 限位防脱 → 检查间隙 → 装另一侧 → 传感器与走线。无动力手动检查时脱开驱动器。调节、排卡和装拆前先隔离所有能源，确认储能已释放、负载已支撑。'),
('03　力从哪里走','接触面 → 弹性垫 → 压头 → 敏感区 → 背板 → 指体。查旁路承力、安装预压、曲面偏载、导线应变和传感器过载。独立标定后换材料或压头要重测。适用上限由量程、标定、机构和被夹物中最弱一项决定。'),
('04　空载才可开始','核对厂家资料、限流、行程、机械止挡、故障响应和防护外独立断能。先脱开执行器校零，再断能联接。先单侧后双侧，低能量空载验证。人、头发、衣物与工具远离运动区。无可靠停机手段就不通电。'),
('05　有支撑接触与释放','先接触有支撑的软物体。出现夹死、异常声音、发热、失联、零点跳变、超限时停止并隔离能量。严禁用身体试夹。升降测试要有可靠支撑、防护和接物托盘，人员避开运动及落物区域。'),
('06　记录边界','安装前后拍同角度照片。把零位、指腹叠厚、孔距、标定编号和控制版本随试验存档。未完成的真机项写待验证。课程没有进行真机装配或通电测试。')])
end=group([
('P2 的仿真判据','取 2.80 至 3.55 s，左右均始终高于 0.1 N，物体最低升高至少 36 mm，窗口波动小于 1 mm，台面和其他支撑各小于 0.001 N。末帧高度偏差小于 0.5 mm 且双侧均低于 0.01 N。真机要按设备另定。'),
('从文章回到五指模型',a('https://mp.weixin.qq.com/s/usHWI0n82siMNn_tJ0aKtA','微信文章')+'　'+a('https://github.com/DexRobot/dexrobot_mujoco/tree/9ab142309aa2392d6923601064d3de8c58ba5ee3','DexRobot 上游')+'　'+a('https://github.com/fulei1232/griplab#readme','GripLab 说明')+'。原文近似案例与改进案例分开。改进版同时修改对位、控制与接触参数，不能归因于某一项。'),
('查模型定义',a('https://mujoco.readthedocs.io/en/3.2.3/XMLreference.html#tendon-fixed','MuJoCo fixed')+'　'+a('https://mujoco.readthedocs.io/en/3.2.3/XMLreference.html#sensor-touch','MuJoCo touch')+'。固定腱是关节变量的线性组合。touch 汇总对应刚体测区内的法向力，也考虑软接触的法线投影。单区总力不能给出连续压力分布。'),
('查实物资料',a('https://mall.dfrobot.com.cn/goods-4173.html','ST3215')+'　'+a('https://mall.dfrobot.com.cn/goods-4015.html','SEN0616')+'　'+a('https://learn.adafruit.com/force-sensitive-resistor-fsr/overview','压敏电阻原理')+'　'+a('https://www.osha.gov/otm/section-4-safety-hazards/chapter-4','机器人风险与防护')+'。按手里实物的版本、机械图和电气说明复核，其他型号的标定曲线不能移用。'),
('结课评审 · 自查 100 分','自主参数化建模及运动核对 25，力学推导与可重跑实验 25，欠驱动和对置设计 20，装配与标定证据 20，误差解释与改版 10。无实物把装机项列为待验，其他 80 分单独计。'),
('答辩只回答三个问题','为什么第一版保留平行四连杆？哪组数据让你换了拇指位置？若出现接触却读零，你用哪两个独立证据区分测区漏读、传感故障和实际脱离？')])
