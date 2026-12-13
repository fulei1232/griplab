from math import radians,sin,cos
def start(h,title):
    return f'<svg class="sheet" viewBox="0 0 700 {h}" role="img" aria-label="{title}" xmlns="http://www.w3.org/2000/svg">'
def tx(x,y,s,c='tx',a='middle'):
    return f'<text x="{x}" y="{y}" class="{c}" text-anchor="{a}">{s}</text>'
def ln(x,y,X,Y,c='dim'):
    return f'<path d="M{x} {y}L{X} {Y}" class="{c}"/>'
def disk(x,y,r,c='hole'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" class="{c}"/>'
def box(x,y,w,h,c='part',r=0):
    return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
def dm(x1,x2,y,y0,t):
    return ln(x1,y0,x1,y+5)+ln(x2,y0,x2,y+5)+ln(x1,y,x2,y)+ln(x1-5,y+5,x1+5,y-5)+ln(x2-5,y+5,x2+5,y-5)+tx((x1+x2)/2,y-8,t)
def pin(x,y,r):
    return disk(x,y,r)+ln(x-1.6*r,y,x+1.6*r,y,'ax')+ln(x,y-r*1.6,x,y+r*1.6,'ax')
def first():
    s=start(236,'A 连杆，孔距 50、宽 11、厚 3')
    s+=box(64,74,488,88,'part',44)+pin(108,118,16.8)+pin(508,118,16.8)+ln(42,118,570,118,'ax')+dm(108,508,40,118,'L = 50')
    s+=box(616,74,24,88)+dm(616,640,40,74,'3')+ln(588,74,588,162)+ln(582,74,607,74)+ln(582,162,607,162)+tx(572,125,'11')
    s+=ln(120,130,177,191)+ln(177,191,245,191)+tx(207,211,'2 × Ø4.2 通孔')+ln(539,149,507,191)+tx(495,211,'R5.5')+tx(313,104,'03   /   BAR','id')
    return s+'</svg>'
def second():
    s=start(382,'B 横梁的正面、顶面与右指局部坐标，销孔和安装孔')
    for y in [75,194]:
        top=y==75
        s+=box(45,y-(27 if top else 21),426,54 if top else 42)+ln(27,y,483,y,'ax')
        if top:
            for x in [198,318]:s+=pin(x,y,6.75)
            s+=dm(198,318,32,75,'40')+tx(55,36,'顶面   /   X Y','id','start')
        else:
            for x in [69,123,393,447]:s+=pin(x,y,6.3)
            s+=dm(69,123,148,194,'18')+dm(123,393,148,194,'90')+dm(393,447,148,194,'18')+dm(45,471,255,219,'')+tx(258,280,'142')+tx(52,306,'正面   /   X Z','id','start')
    s+=ln(258,40,258,230,'ax')+tx(52,344,'4 × Ø4.2 沿 Y      /      2 × Ø4.5 沿 Z','tx','start')
    s+=box(532,62,120,56)+box(540,118,32,208)+box(524,210,16,112,'pad')
    for x in [556,628]:s+=pin(x,90,8.4)
    s+=dm(556,628,38,90,'18')+ln(556,104,556,342,'ax')+ln(587,118,587,326)+ln(582,118,592,118)+ln(582,326,592,326)+tx(606,228,'52')+tx(582,364,'右指   /   X Z','id')
    return s+'</svg>'
def layout():
    s=start(390,'C 双节指和三档拇指座，双节相切状态，40 度档')
    s+='<g transform="translate(74,79) scale(3.4)">'
    def pt(x,y,a,r):
        return x+r*cos(radians(a)),y-r*sin(radians(a))
    s+=box(-12,-18,100,104,'board',2)
    C=(32,30)
    s+=disk(*C,16,'object')
    s+=ln(*C,86,30,'ax')
    for a in (15,40,55):
        if a==40:
            s+=f'<g transform="translate(32,30) rotate(-{a})">'+box(20,-6,28,12,'part thin')+box(16,-8,4,16,'pad')+'</g>'
        s+=ln(*C,*pt(*C,a,49),'ax')
        for r in (28,44):s+=disk(*pt(*C,a,r),2.1)
    x,y=0,0
    for l,angle in [(44,19.72084247),(32,47.58593247)]:
        s+=f'<g transform="translate({x},{y}) rotate({90-angle})">'+box(-4,-4,l+8,8,'link',4)+'</g>'+disk(x,y,2.1)
        x,y=pt(x,y,angle-90,l)
    s+=disk(x,y,2.1)+disk(*C,2.1)+'</g>'
    for x,y,t in [(55,68,'O'),(201,167,'C'),(178,209,'Ø32'),(67,160,'44'),(143,283,'32'),(353,137,'15°'),(320,65,'40°'),(269,39,'55°')]:s+=tx(x,y,t)
    for i,(t,u) in enumerate([('01  /  近节 + 远节','孔距 44、32  ·  宽 8  ·  厚 3'),('02  /  固定圆柱','中心 (32, −30)  ·  半径 16'),('03  /  拇指定位','从 C 量 28 与 44，沿线开孔'),('04  /  两层错开','近节离板 1，远节离板 5')]):
        s+=tx(422,64+83*i,t,'id','start')+tx(422,95+83*i,u,'tx','start')
    return s+'</svg>'
def kinematics():
    s=start(281,'P2 正视运动简图，由开口滑块控制')
    s+=box(206,166,100,100,'object',3)+box(114,14,284,28,'part',3)
    for d in (-1,1):
        for j in [45,63]:
            x=256+d*j*2;s+=ln(x,28,x-d*24,125,'liveRod')+disk(x,28,5)
        s+=f'<g class="liveJaw" data-d="{d}">'+box(256+(90 if d>0 else -126)-12,114,60,28)+box(256+d*90-8,142,16,104)+box(256+d*78-4,188,8,56,'pad')
        for j in [45,63]:s+=disk(256+d*j*2,128,5)
        s+='</g>'
    s+=tx(451,92,'G   /   mm','id','start')+'<text class="value" x="451" y="138" id="opening">50</text>'+tx(451,193,'向上移动   /   mm','id','start')+'<text class="value" x="451" y="240" id="rise">1.46</text>'
    return s+'</svg>'
