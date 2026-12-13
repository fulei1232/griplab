"""人民币样机预算。改变单价和数量后运行本脚本，可重建 CSV。"""
import csv,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
items=[
 ['总线舵机 ST3215 · 12 V',2,129,129,'商城参考，需重做电机支架、输出连接与限位','https://mall.dfrobot.com.cn/goods-4173.html'],
 ['薄膜压力传感器 SEN0616',2,32,32,'商城参考，含转接板，单点测力需标定','https://mall.dfrobot.com.cn/goods-4015.html'],
 ['串行总线舵机驱动板',1,29,29,'分类页参考价，需核对协议、接口与供电','https://mall.dfrobot.com.cn/category-224-0-0-0-0-15-sort_order-DESC-1.html'],
 ['主控与采集板',1,25,60,'估价，含采样接口与小配件',''],
 ['低压供电与线束',1,50,90,'估价，按两路负载留出电流余量',''],
 ['结构件打印与支架',1,70,160,'估价，外协塑料件，非铝件机加工报价',''],
 ['销轴、舵盘、紧固件与指腹',1,50,100,'估价，含垫圈、弹性垫及胶材',''],
 ['改版、补打与运费',1,50,120,'预留一次局部修改，超出需另计',''],
 ['电动升降套件（可选）',1,200,500,'估价，导轨、驱动、支架和限位，需与负载匹配','']]
if __name__=='__main__':
    with (root/'budget.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f);wr.writerow(['物料','数量','低单价_元','高单价_元','低小计_元','高小计_元','口径','来源'])
        for n,q,a,b,s,u in items:wr.writerow([n,q,a,b,q*a,q*b,s,u])
        for k,n in [(8,'手动抬升合计'),(9,'含电动升降合计')]:
            wr.writerow([n,'','','',*[sum(r[1]*r[j] for r in items[:k]) for j in (2,3)],'不含人工、设备购置、商业五指手及他山传感器',''])
    (root/'ui'/'budget.json').write_text(json.dumps(items,ensure_ascii=False,indent=1))
