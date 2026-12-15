import csv, collections

# ---------------- 区域（来自 Anchors_v1.0.csv 与 Streets_OSM_v1.0.geojson）----------------
ZONES = [
 ("Z_P2","2号码头登船区","P2 中环2号码头","码头/登船"),
 ("Z_P3","3号码头登船区","P3","码头/登船"),
 ("Z_P4","4号码头登船区与外街","P4","码头/登船"),
 ("Z_P5","5号码头登船区与外空地","P5","码头/登船"),
 ("Z_P6","6号码头登船区","P6","码头/登船"),
 ("Z_P7","7号码头登船区","P7","码头/登船"),
 ("Z_P8","8号码头登船区","P8","码头/登船"),
 ("Z_QAY","干诺道中沿线街面","Streets: 干诺道中","街面"),
 ("Z_FIN","金融街一带","Streets: 金融街","街面"),
 ("Z_F1_PLZ","国金一期外平台","F1","平台"),
 ("Z_F2_TER","二期外露台","F2","露台"),
 ("Z_F2_ROOF","二期天台","F2 顶部 mPD 408.2","天台"),
 ("Z_FM_BRG","二期裙楼连廊与台阶","FM + 96段步道/24段台阶","连廊"),
 ("Z_E_PAV","交易广场外管理亭","E1-E3","街边小场景"),
 ("Z_J1","怡和大厦周边","J1","街面"),
 ("Z_KLG","康乐广场","Streets: 康乐广场","广场"),
 ("Z_PED","毕打街/德辅道中","Streets","街面"),
 ("Z_SEA","维港海面","水面","水域"),
 ("Z_FERRY","渡轮甲板","水面","载具内"),
]

# ---------------- 全局变量 ----------------
FLAGS = [
 ("honesty","int","0","-4..+6","诚实值"),
 ("mom_reply","enum","none","A=早点回 B=你放多少 C=已读不回","第一章回复母亲"),
 ("recon_action","enum","none","ignore/mark/ask","1-4 对账动作"),
 ("report_style","enum","none","truth/vague","1-6 收盘报告"),
 ("note_place","enum","none","here/pier","1-5 便条打开地点"),
 ("box_delivered","bool","false","","1-7 夜活完成"),
 ("tuition_gap","int","8000","0..8000","阿燕学费缺口"),
 ("owes_crab","bool","false","","是否向蟹叔借钱"),
 ("file_half","enum","none","lin/jian","档案柜各自拿到的一半"),
 ("leak_level","int","0","0..3","对陈子轩透露程度"),
 ("route_replan","bool","false","","已知7号码头航线规划"),
 ("akun_tea","int","0","0..3","老船员茶摊听完段数"),
 ("found_page","bool","false","","找到缺页"),
 ("file_choice","enum","none","give/refuse/half","3-4 文件处理"),
 ("tide_line","bool","false","","三人同坐长椅隐藏对话"),
 ("trust","int","0","0..3","三人信任度"),
 ("client_trust","int","50","0..100","客户信任"),
 ("treaty_stance","enum","none","negotiate/persuade/oppose","同意书立场"),
 ("article_pick","enum","none","LR/LS/RS","L名单 R赎回 S说法 取其二"),
 ("meeting_choice","enum","none","truth/vague/cover","董事会选择"),
 ("first_speaker","enum","none","lin/kun/man","长椅先开口者"),
 ("panic","int","20","0..100","恐慌指数"),
 ("article_ver","enum","none","full/anon/cut","稿件版本"),
 ("publish","enum","none","now/delay/no","是否发稿"),
 ("crab_truth","bool","false","","蟹叔真相"),
 ("mom_state","enum","none","notified/halved/zero","母亲账户状态"),
 ("list_seen","bool","false","","林照已发现异常划转与名单雏形"),
 ("list_proof","int","0","0..3","证据件数：执行版/旧版/证物"),
 ("vault_docs","bool","false","","拿到蟹叔留下的原始凭证"),
 ("countdown_day","int","30","0..30","距结算日天数；第七章改为小时"),
 ("exec_time","enum","16:00","16:00/15:00","名单执行时刻（第六章末被提前）"),
 ("liang_pressure","int","0","0..5","梁世昌施压累计"),
 ("legal_letter","bool","false","","简曼收到律师函"),
 ("safe_offer","bool","false","","林照收到安全位置"),
 ("fake_news","bool","false","","假消息已放出"),
 ("route_closed","bool","false","","7号码头航线被提前关闭"),
 ("ferry_early","bool","false","","最后一班渡轮提前"),
 ("act_freeze","bool","false","","林照完成冻结执行"),
 ("act_deliver","bool","false","","阿坤完成送原件过海"),
 ("act_publish","bool","false","","简曼完成收市发稿"),
]

# ---------------- 节点 ----------------
# 字段：id, layer, chapter, pov, name, trigger, requires, actions, sets, unlocks, fail_skip
N = []
def n(*a): N.append(a)

# L1 主线（M）——Chapter 1
n("M1-01","L1","1","阿坤","出船前","START | TIME>=06:10 & ENTER(Z_P2)","","检查引擎/燃油/救生；系缆；可选听蟹叔旧事","","M1-07;S-CRAB-1","未听旧事则S-CRAB-1不触发")
n("M1-02","L1","1","林照","赶班","START | TIME>=07:25 & ENTER(Z_P2)","","下船→走向干诺道中；回复母亲语音","mom_reply","M1-04","已读不回则mom_reply=C")
n("M1-03","L1","1","简曼","取材","START | TIME>=08:00 & ENTER(Z_P2)","","拍摄人流，对话三类路人","","M1-05","少于三人则对话素材减少")
n("M1-04","L1","1","林照","对账","DONE(M1-02) & TIME>=09:30 & ENTER(Z_F1_PLZ)","M1-02","手机对照两列数字，发现万分之三差异","recon_action","M1-06;S-EVE-1","")
n("M1-05","L1","1","简曼","便条","DONE(M1-03) & TIME>=12:30 & ENTER(Z_FM_BRG)","M1-03","接旧同事便条","note_place","M1-08","")
n("M1-06","L1","1","林照","收盘报告","DONE(M1-04) & TIME>=16:00 & ENTER(Z_F1_PLZ)","M1-04","梁世昌平台对话；提交报告","report_style;honesty","M1-08","vague:honesty+0；truth:+1")
n("M1-07","L1","1","阿坤","夜活","DONE(M1-01) & TIME>=18:40 & ENTER(Z_P2)","M1-01","夜航避让，对岸靠岸","box_delivered=true","M1-08;M6-01","")
n("M1-08","L1","1","三人","夜航","DONE(M1-05,M1-06,M1-07)","M1-05;M1-06;M1-07","最后一班渡轮自由走动，镜头拉远","","CHAP2_OPEN","")
# Chapter 2
n("M2-01","L1","2","林照","母亲的汤","CHAP2_OPEN & ENTER(Z_P3) & TIME>=17:30","M1-08","母亲码头接人，二选一对话","honesty±1;mom_ref","M2-04;S-MOM-1","")
n("M2-02","L1","2","阿坤","学费","CHAP2_OPEN & ENTER(Z_QAY)","M1-08","与阿燕对话；搬货","tuition_gap","M2-04;S-AYAN-1","")
n("M2-03","L1","2","简曼","停薪电话","CHAP2_OPEN & ENTER(Z_FM_BRG)","M1-08","周启明来电，得钥匙","key_given=true","M2-04;S-ZHOU-1","")
n("M2-04","L1","2","三人","同一个中午","DONE(任意2个 of M2-01..03) & TIME>=12:00 & ENTER(Z_FIN)","","90s内三视角收集句子","line_noon=true","M2-05","")
n("M2-05","L1","2","林照/简曼","档案柜","DONE(M2-04) & ENTER(Z_E_PAV)","M2-04","各取一半复印件，一次对话","file_half","M3-03;CHAP3_OPEN","")
# Chapter 3
n("M3-01","L1","3","林照","同学邀约","CHAP3_OPEN & ENTER(Z_F2_TER)","M2-05","站着对话","leak_level;honesty","M3-04;S-ZIXUAN-1","")
n("M3-02","L1","3","阿坤","旧同事","CHAP3_OPEN & ENTER(Z_P4)","M2-05","阿强对话；发现规划","route_replan=true","M3-02b;M4-02","")
n("M3-02b","L1","3","阿坤","老船员的茶","DONE(M3-02) & ENTER(Z_P4)","M3-02","听三段旧事（可选）","akun_tea","M7-03","每段+1，最多3")
n("M3-03","L1","3","简曼","缺页","CHAP3_OPEN & key_given & ENTER(Z_QAY)","M2-03;M2-05","找三处存放点线索","found_page=true","M3-04","")
n("M3-04","L1","3","林照/简曼","连廊追逐","DONE(M3-01,M3-03) & ENTER(Z_FM_BRG)","M3-01;M3-03","20分钟内赶路→天桥相撞→选择","file_choice","M3-05;M4-04","")
n("M3-05","L1","3","三人","同一条长椅","DONE(M3-04) & ENTER(Z_P2) & TIME>=22:00","M3-04","自由对话；三人都坐下触发隐藏","tide_line;trust+1","CHAP4_OPEN","")
# Chapter 4
n("M4-01","L1","4","林照","赎回日","CHAP4_OPEN & ENTER(Z_F1_PLZ) & TIME>=09:00","M3-05","9/11/13点三批来电","client_trust;panic+3","M4-04","")
n("M4-02","L1","4","阿坤","同意书","CHAP4_OPEN & ENTER(Z_P5)","M3-02","老船员群像对话","treaty_stance","M4-05;M6-01","")
n("M4-03","L1","4","简曼","选稿","CHAP4_OPEN & TIME>=21:00 & ENTER(Z_P5)","M3-05","三取二","article_pick","M5-04","")
n("M4-04","L1","4","林照","董事会","DONE(M4-01) & TIME>=16:00 & ENTER(Z_F2_ROOF)","M4-01","天台+会议语音，15分钟倒计时","meeting_choice;honesty;panic","M4-05","")
n("M4-05","L1","4","三人","谁先开口","DONE(M4-02,M4-03,M4-04) & ENTER(Z_P5)","M4-02;M4-03;M4-04","三人长椅","first_speaker;trust+1","CHAP5_OPEN","")
# Chapter 5
n("M5-01","L1","5","按first_speaker","传话","CHAP5_OPEN","M4-05","沿Z_QAY→Z_FIN→Z_PED→Z_J1跟踪那句话","panic±","M5-02;M5-03;M5-04","")
n("M5-02","L1","5","林照","排队","DONE(M5-01) & ENTER(Z_F1_PLZ)","M5-01","三次路人对话","panic±5","M5-05","")
n("M5-03","L1","5","阿坤","班次","DONE(M5-01) & ENTER(Z_P6)","M5-01","3分钟内疏导三批人流","last_ferry_early?","M5-05","")
n("M5-04","L1","5","简曼","发稿","DONE(M5-01) & ENTER(Z_FM_BRG)","M5-01;M4-03","选择发/缓发/不发","publish;panic","M5-05","不发：第七章街上反响偏冷")
n("M5-05","L1","5","三人","康乐广场","DONE(M5-02,M5-03,M5-04) & ENTER(Z_KLG)","","自由对话","trust±1","CHAP6_OPEN","")
# Chapter 6
n("M6-01","L1","6","阿坤","箱子","CHAP6_OPEN & box_delivered & ENTER(Z_SEA)","M1-07;M4-02","驾船，打开箱子，认出蟹叔","crab_truth=true","M6-04;S-CRAB-3","")
n("M6-02","L1","6","林照","余额","CHAP6_OPEN & ENTER(Z_P7)","M5-05","按meeting_choice分三路","mom_state","M6-04;S-MOM-3","")
n("M6-03","L1","6","简曼","删稿","CHAP6_OPEN & ENTER(Z_P7)","M5-05","逐名标注：保留/匿名/删除","article_ver","M6-04;S-ZHOU-3","")
n("M6-04","L1","6","三人","同船","DONE(M6-01,M6-02,M6-03) & ENTER(Z_SEA)","","三人在船上依次讲述","trust±","CHAP7_OPEN","")
# Chapter 7
n("M7-01","L1","7","简曼","反响","CHAP7_OPEN & ENTER(Z_J1) & TIME>=14:00","M6-04","三位路人对话，反应取决于article_ver/publish","","M7-04","")
n("M7-02","L1","7","林照","天台","CHAP7_OPEN & ENTER(Z_F2_ROOF) & TIME>=15:20","M6-04","与梁世昌最后一次对话","lin_end","M7-04","")
n("M7-03","L1","7","阿坤","最后一次出船","CHAP7_OPEN & ENTER(Z_P8) & TIME>=16:00","M6-04","出海回望，按akun_tea解锁对白","kun_end","M7-04","")
n("M7-04","L1","7","三人","熄灯","DONE(M7-01,M7-02,M7-03) & TIME>=17:30","","自由走动；收尾支线","","M7-05","")
n("M7-05","L1","7","三人","最后一班渡轮","DONE(M7-04) & ENTER(Z_P8) & TIME>=19:00","","结局判定→播放结局","ENDING","","")

# L2 角色线（S-*）
n("S-MOM-1","L2","2","林照","母亲线·汤","DONE(M2-01)","M2-01","母亲称呼变更","mom_title","S-MOM-2","")
n("S-MOM-2","L2","4","林照","母亲线·来电","CHAP4_OPEN & TIME>=20:00","S-MOM-1","母亲来电问『你那边是不是很难』","honesty±1","S-MOM-3","")
n("S-MOM-3","L2","6","林照","母亲线·余额","DONE(M6-02)","M6-02","按mom_state演出","","E-ALL","")
n("S-CRAB-1","L2","1","阿坤","蟹叔线·旧事","DONE(M1-01) & listened","M1-01","蟹叔讲码头旧事","","S-CRAB-2","")
n("S-CRAB-2","L2","4","阿坤","蟹叔线·同意书","DONE(M4-02)","M4-02","蟹叔与老船员对话","owes_crab=true","S-CRAB-3","")
n("S-CRAB-3","L2","6","阿坤","蟹叔线·真相","DONE(M6-01)","M6-01","电话对话","","M7-03","")
n("S-AYAN-1","L2","2","阿坤","阿燕线·学费","DONE(M2-02)","M2-02","凑学费","tuition_gap","S-AYAN-2","")
n("S-AYAN-2","L2","6","阿坤","阿燕线·入学","CHAP6_OPEN & tuition_gap==0","S-AYAN-1","阿燕短信","","E-ALL","")
n("S-ZHOU-1","L2","2","简曼","周启明线·钥匙","DONE(M2-03)","M2-03","","","S-ZHOU-2","")
n("S-ZHOU-2","L2","4","简曼","周启明线·选稿","DONE(M4-03)","M4-03","电话劝说","","S-ZHOU-3","")
n("S-ZHOU-3","L2","6","简曼","周启明线·删稿","DONE(M6-03)","M6-03","电话","","M7-01","")
n("S-EVE-1","L2","1","林照","Eve线·提醒","DONE(M1-04)","M1-04","Eve两次提醒","","S-EVE-2","")
n("S-EVE-2","L2","4","林照","Eve线·董事会前","DONE(M4-01)","M4-01","Eve在天台下方短信","","M4-04","")
n("S-ZIXUAN-1","L2","3","林照","陈子轩线","DONE(M3-01)","M3-01","按leak_level给出消息","month_end_info","M4-01","")

# L3 支线/活动（A-*）
n("A-01","L3","1-7","阿坤","码头夜聊","ENTER(Z_P2..Z_P8) & TIME>=21:00","","陪老船员聊天","","","")
n("A-02","L3","1-7","简曼","街头摄影","ENTER(Z_QAY|Z_FIN|Z_PED)","","在三处取景，集齐解锁画册","","","")
n("A-03","L3","1-7","林照","天台观景","ENTER(Z_F2_ROOF)","M4-04","每日一次，看维港日落","","","")
n("A-04","L3","3-7","阿坤","修缆","ENTER(Z_P4..Z_P8)","M3-02","帮老船员修缆，每次+1好感","","","")
n("A-05","L3","2-7","简曼","街头乐手","ENTER(Z_E_PAV|Z_KLG)","","听一段，收集旋律","","","")

# L0 世界层（W-*）
n("W-01","L0","*","—","潮汐","TIME 06:00/12:30/18:00/00:30","","潮位高低影响码头下层可通行","","","")
n("W-02","L0","5-7","—","恐慌≥31","panic>=31","","人群聚集，广播提醒","","","")
n("W-03","L0","5-7","—","恐慌≥61","panic>=61","","连廊拥挤；最后一班提前；直升机灯光","","","")
n("W-04","L0","*","—","天色","TIME","","06:00日出/17:40日落/19:00夜","","","")

# L4 系统/随机（X-*）
n("X-01","L4","*","—","迷路游客","RANDOM(15min) & ENTER(Z_QAY|Z_FIN)","","指路，成功+1好感","","","冷却20min")
n("X-02","L4","*","—","保安拦截","RANDOM & ENTER(Z_F1_PLZ|Z_E_PAV)","","驱离或出示证件","","","")
n("X-03","L4","*","—","失物","RANDOM & ENTER(Z_P2..Z_P8)","","归还失物","","","")

# L5 结局（E-*）
n("E-D","L5","7","三人","结局D·潮线","M7-05 & trust>=3 & tide_line","M7-05","三人留在8号码头看潮涨","","","")
n("E-C","L5","7","三人","结局C·公开","M7-05 & honesty>=4 & article_ver==full & publish==now","M7-05","岸上有人在等","","","")
n("E-A","L5","7","三人","结局A·留下","M7-05 & trust>=2 & honesty>=2","M7-05","","","","")
n("E-B","L5","7","三人","结局B·离开","M7-05","M7-05","兜底","","","")


# ---------------- 主线驱动补丁（见 ../11_主线驱动.md）----------------
IDX={"id":0,"layer":1,"chapter":2,"pov":3,"name":4,"trigger":5,"requires":6,"actions":7,"sets":8,"unlocks":9,"fail_skip":10}
N=[list(x) for x in N]
def P(i,**kw):
    r=[x for x in N if x[0]==i][0]
    for k,v in kw.items():
        j=IDX[k]
        r[j]=v(r[j]) if callable(v) else v
add=lambda t:(lambda o:(o+";"+t) if o else t)
cat=lambda t:(lambda o:o+t)
P("M1-04",actions=cat("；发现一批账户被提前划转，收款备注出现自己的名字，他没授权过"),sets=add("list_seen=true"),unlocks=add("O-01"))
P("M2-05",actions=cat("；两半拼起来是二十年前的一份名单，格式与今日划转一致"),sets=add("list_proof+1(旧版)"))
P("M3-04",unlocks=add("M3-06"))
P("M4-01",requires="M3-05;M3-06")
P("M4-04",requires="M4-01;O-03",actions=cat("；梁世昌给林照留一个安全位置"))
P("M5-03",sets="ferry_early")
P("M6-01",sets="crab_truth=true;vault_docs=true;list_proof+1(证物)",actions=cat("；箱内有蟹叔二十年前被迫签字的手写声明"))
P("M6-04",actions=cat("；三人交出各自手里那一份，证据链第一次完整"),unlocks=add("O-06"))
P("M7-01",requires="M6-04;O-06",actions="收市钟响发稿（需list_proof>=2；越早发越无证据，越晚钱已走）",sets="act_publish")
P("M7-02",requires="M6-04;O-06",actions="用Eve授权冻结执行（需list_proof>=2），并与梁世昌最后一次对话",sets="act_freeze;lin_end")
P("M7-03",requires="M6-04;O-06",actions="驾船把原件送过海，须在渡轮停航前（需vault_docs）",sets="act_deliver;kun_end")
P("W-03",actions="连廊拥挤；最后一班提前(ferry_early=true)；直升机灯光")
n("M3-06","L1","3","林照/简曼","确认执行日","DONE(M3-04) & ENTER(Z_FM_BRG)","M3-04","林照查系统：执行日=十二月最后一个交易日16:00","countdown_day=set;list_proof+1(执行版)","M4-01","倒计时从此开始")
N=[x if isinstance(x,list) else list(x) for x in N]
for r in [
 ("O-01","L6","1","梁世昌","试探","DONE(M1-04) & TIME>=17:00","M1-04","召见林照：『有些事，该你知道了』，观察反应","liang_pressure+1","","")
 ,("O-02","L6","3","梁世昌","挖角与律师函","CHAP3_OPEN","M2-05","陈子轩试探林照知道多少；旧报社法务给简曼发函","legal_letter=true;liang_pressure+1","M3-01","")
 ,("O-03","L6","4","梁世昌","有序赎回与安全位置","DONE(M4-01) & TIME>=15:30","M4-01","董事会前把『优先赎回』包装成『有序赎回』","safe_offer=true;liang_pressure+1","M4-04","")
 ,("O-04","L6","5","梁世昌","假消息","CHAP5_OPEN","M4-05","散布『本月底可全额兑付』，让散户留着不走","fake_news=true","M5-01","若fake_news且玩家不戳穿：panic-10但散户损失加重")
 ,("O-05","L6","6","梁世昌","潮会上门","CHAP6_OPEN","M5-05","潮会逼蟹叔交箱；7号码头航线提前关闭","route_closed=true;liang_pressure+1","M6-01","")
 ,("O-06","L6","6","梁世昌","执行提前","DONE(M6-04)","M6-04","得知证据链成形，执行提前一小时","exec_time=15:00","M7-01;M7-02;M7-03","")
 ,("O-07","L6","7","梁世昌","盯场","CHAP7_OPEN & TIME>=14:00","O-06","亲自在二期盯着执行；最后一次劝说","","","")
 ,("W-05","L0","*","—","结算倒计时","DAY_CHANGE","","右上角显示距结算N天；第七章换为N小时，exec_time=15:00后重算","countdown_day","","")
]: N.append(list(r))
# 结局：拦截成败
for r in N:
    if r[0]=="E-C": r[5]="M7-05 & act_publish & !act_freeze"; r[7]="真相公开，钱已走一部分"
    if r[0]=="E-A": r[5]="M7-05 & trust>=2 & honesty>=2 & (act_freeze|act_deliver)"
N.append(list(("E-S","L5","7","三人","结局S·拦截","M7-05 & act_freeze & act_deliver & act_publish","M7-05","三条线同时成功，名单未执行","","","")))
N.append(list(("E-P","L5","7","三人","结局P·部分拦截","M7-05 & (act_freeze+act_deliver+act_publish)==2","M7-05","两条成功，一部分钱已走","","","")))

# ---------------- 输出 CSV ----------------
cols=["id","layer","chapter","pov","name","trigger","requires","actions","sets","unlocks","fail_skip"]
with open("chains.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(cols); w.writerows(N)
with open("flags.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["key","type","default","range","note"]); w.writerows(FLAGS)
with open("zones.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["zone","name","asset_ref","type"]); w.writerows(ZONES)

# ---------------- 校验 ----------------
ids={x[0] for x in N}
refs=collections.Counter()
bad=[]
import re
for x in N:
    for fld in (x[6],x[9]):
        for r in re.split(r"[;,]",fld):
            r=r.strip()
            m=re.match(r"^(M\d-\d+b?|S-[A-Z]+-\d|A-\d+|W-\d+|X-\d+|O-\d+|E-[A-DPS])$",r)
            if m and r not in ids: bad.append((x[0],r))
print("nodes",len(N),"dangling",bad)

# ---------------- 输出 Markdown ----------------
L={"L0":"世界层 World","L1":"主线层 Main","L6":"对手层 Antagonist","L2":"角色线层 Character","L3":"支线/活动层 Side","L4":"系统/随机层 System","L5":"结局层 Endings"}
o=[]
o.append("# 逆潮 · NDD（Narrative Design Document）\n")
o.append("> 版本 v0.1。多层、触发驱动、链式结构。数据源：`chains.csv`、`flags.csv`、`zones.csv`（本文件由 `build.py` 生成，改数据请改脚本再生成）。\n> 场景受 `../00_资产约束.md` 限制：只有室外，楼内为过场。\n")
o.append("## 1 分层\n")
o.append("| 层 | 作用 | 前缀 |\n|---|---|---|")
for k,v in L.items():
    pre={"L0":"W-","L1":"M章-序","L6":"O-","L2":"S-","L3":"A-","L4":"X-","L5":"E-"}[k]
    o.append(f"| {k} {v} | "+{"L0":"时间、潮汐、恐慌指数、结算倒计时","L1":"七章必经任务","L6":"梁世昌主动出手：试探、挖角、假消息、提前执行","L2":"人物长线：母亲、蟹叔、阿燕、周启明、Eve、陈子轩","L3":"可选活动，不阻塞主线","L4":"随机街头事件，带冷却","L5":"终章结算"}[k]+f" | {pre} |")
o.append("\n## 2 触发器语法\n")
o.append("""| 写法 | 含义 |
|---|---|
| `START` | 新游戏即可用 |
| `TIME>=HH:MM` | 游戏内时间到达 |
| `ENTER(Z_xxx)` | 玩家进入区域（见区域表） |
| `DONE(ID)` / `DONE(A,B)` | 前置任务完成（全部） |
| `DONE(任意2个 of …)` | 完成其中任意两项 |
| `CHAPn_OPEN` | 第 n 章开启（上一章 `M?-08/05/…` 完成后置位） |
| `flag==值`、`flag>=值` | 变量条件 |
| `RANDOM(Nmin)` | 约每 N 分钟尝试一次 |
| 多条件用 `&`；备选用 `\\|` | |
""")
o.append("## 3 区域表（Zone）\n")
o.append("| ID | 名称 | 资产来源 | 类型 |\n|---|---|---|---|")
for z in ZONES: o.append("| "+" | ".join(z)+" |")
o.append("\n## 4 全局变量\n")
o.append("| key | 类型 | 默认 | 取值 | 说明 |\n|---|---|---|---|---|")
for f_ in FLAGS: o.append("| "+" | ".join(f_)+" |")
o.append("\n## 5 链条（节点表）\n")
o.append("字段：`触发` 满足即开始；`前置` 必须已完成；`写入` 完成后改变的变量；`解锁` 完成后开放的后续节点。\n")
for lay in ["L1","L6","L2","L3","L0","L4","L5"]:
    o.append(f"\n### {lay} {L[lay]}\n")
    if lay=="L1":
        cur=None
    rows=[x for x in N if x[1]==lay]
    o.append("| ID | 章 | 视角 | 名称 | 触发 | 前置 | 行为 | 写入 | 解锁 | 失败/跳过 |\n|---|---|---|---|---|---|---|---|---|---|")
    for x in rows:
        o.append(f"| {x[0]} | {x[2]} | {x[3]} | {x[4]} | `{x[5].replace("|","\\|")}` | {x[6]} | {x[7]} | {x[8]} | {x[9]} | {x[10]} |")
o.append("\n## 6 主要链（一条条）\n")
chains=[
 ("主线链","M1-01/02/03 → M1-04/05/06/07 → M1-08 → M2-01/02/03 → M2-04 → M2-05 → M3-01/02/03 → M3-04 → M3-05 → M4-01/02/03 → M4-04 → M4-05 → M5-01 → M5-02/03/04 → M5-05 → M6-01/02/03 → M6-04 → M7-01/02/03 → M7-04 → M7-05 → E-*"),
 ("母亲链","M1-02(mom_reply) → M2-01 → S-MOM-1 → S-MOM-2 → M4-04(meeting_choice) → M6-02(mom_state) → S-MOM-3 → E-*"),
 ("蟹叔链","M1-01(听旧事) → S-CRAB-1 → M3-02/M3-02b → M4-02(treaty_stance) → S-CRAB-2 → M6-01(crab_truth) → S-CRAB-3 → M7-03"),
 ("阿燕链","M2-02 → S-AYAN-1(tuition_gap) → S-AYAN-2(入学短信) → E-*"),
 ("周启明链","M2-03(key) → S-ZHOU-1 → M3-03(缺页) → M4-03 → S-ZHOU-2 → M6-03 → S-ZHOU-3 → M7-01"),
 ("诚实值链","M1-06 → M2-01 → M3-01 → M4-04 → M7-02 → E-C/E-A 判定"),
 ("恐慌链","M4-01(+3) → M4-04 → M5-01/02/04 → W-02/W-03 → 第七章人流与最后一班渡轮"),
 ("信任链","M3-05(+1) → M4-05(+1) → M5-05(±1) → M6-04(±) → E-D/E-A 判定"),
 ("隐藏链","M3-05(tide_line=true) ∧ trust=3 → E-D"),
 ("名单链（核心）","M1-04(list_seen) → M2-05(list_proof+1 旧版) → M3-06(list_proof+1 执行版，倒计时开始) → M6-01(vault_docs，list_proof+1 证物) → M6-04(证据链完整) → M7-01/02/03(三线同步) → E-S/E-P/E-C"),
 ("对手链","O-01 试探 → O-02 挖角/律师函 → O-03 安全位置 → O-04 假消息 → O-05 潮会/封航 → O-06 执行提前 → O-07 盯场"),
 ("倒计时链","M3-06(countdown_day开始) → W-05(每日递减) → O-06(exec_time=15:00) → 第七章按小时倒数"),
]
for t,c in chains: o.append(f"- **{t}**：{c}")
o.append("\n## 7 结局判定（按顺序检查，先中先出）\n")
o.append("1. E-S：三条线同时成功（act_freeze & act_deliver & act_publish）\n2. E-D：`trust>=3 & tide_line`（隐藏）\n3. E-P：三条线成功两条\n4. E-C：只有 act_publish，未冻结\n5. E-A：`trust>=2 & honesty>=2 & (act_freeze|act_deliver)`\n6. E-B：兜底\n")
o.append("## 8 已知待办\n")
o.append("- 变量范围和阈值为初值，需试玩后调。\n- `A-` 和 `X-` 层只有骨架，台词和奖励待补。\n- 名单、倒计时、对手层已按 `../11_主线驱动.md` 接入；场景文件 03–09 仍是旧写法，待逐章改写。\n- 人物与动作资产不在本仓库，节点的演出需求以 `../00_资产约束.md` 为准。\n")
open("NDD.md","w",encoding="utf-8").write("\n".join(o))
