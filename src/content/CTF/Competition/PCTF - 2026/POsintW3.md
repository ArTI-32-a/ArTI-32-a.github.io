---
title: Osint - Week3
status: published
pubDate: 2026-12-01
type: Osint
tags:
- geolocation
- image-analysis
- landmark-identification
- poi-search
- brt
- route-inference
- aviation
- aircraft-registration
- flight-tracking
- sun-position
---
### 01 ljnljn的日常生活（5）
#### 题目
阳光顺着站台弧形的蓝顶倾泻下来，在地面铺出层层叠叠的光影。ljnljn这一趟不是跟着老师开会，是专程出来参加校外的比赛。

白天的赛场节奏很紧，屏幕上滚动的题目、键盘敲击的声响、和队友之间简短利落的交流，每一分注意力都绷着。比赛结束之后没有多余闲逛的时间，他站在站台里等候班车，喧嚣慢慢从耳边退下去。风掠过站台，裹挟着晴日里暖融融的气息，难得有这样一段可以放空的间隙。

他低头整理了一下随身的背包，把比赛用的设备稳妥收好。心里还在复盘刚刚赛场里的得失，哪里处理得顺利，哪里还有欠缺，思绪翻来翻去。他清楚，等下上车之后，这段外出参赛的行程就走向尾声。赛场是另一种考场，和警校平日里的训练、课业一样，都是打磨自己的过程。

短暂离开校园奔赴赛场，像是一次小的试炼。见过不一样的对手，试过自己的上限，等到踏上返程的车，就要收起这一段赛场里的起伏，回归到规律严肃的日常里。



问：请问该站名字叫什么（flag格式为PCTF{名称}，如PCTF{火车站站}）


<a href="/Download/WpCTF/Comp/P26/Os/t5.zip" download>
    文件
</a>

#### 答案
PCTF{嘉庚体育馆站}

#### 过程
这是刚打完美亚杯吗（）又是厦门又是16号返回（）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/1.png" alt="" style="max-width: 80%; height: auto;">

这里写着BRT，并且前往厦门北站

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/2.png" alt="" style="max-width: 80%; height: auto;">

并且有快1跟快6

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/3.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/4.png" alt="" style="max-width: 80%; height: auto;">

找两条线汇合的地方

注意到原图有桥，优先怀疑过河的两站，并且右侧（结合面向桥，应该是朝着河的方向）有居民楼

正好符合嘉庚体育馆站

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/5.png" alt="" style="max-width: 80%; height: auto;">



### 02 ljnljn的日常生活（6）
#### 题目
舷窗外铺着一望无际的浅蓝，薄云像揉开的棉絮散在天际，今天的天气好得不像话。飞机平稳地向前滑行，机舱里安静，只有引擎低低的嗡鸣裹着他。

刚刚结束的比赛还在脑海里反复回放，赛场里急促的思考、指尖飞快敲击键盘的紧张感，那些悬着的心绪，到此刻才慢慢落定。有遗憾，也有收获，这一趟出门，算是给自己交上了一份答卷。他靠在座椅上，目光落在窗外澄澈的蓝天里，暂时不用去琢磨题目，不用紧绷着神经应对瞬息万变的赛况。

他清楚这趟航程的终点，是警校，是规律的作息、日复一日的训练和学习。外出参赛的这段经历，像一次短暂的远行试炼，跳出熟悉的校园节奏，去和别的对手较量，看清自己还有多少需要补足的地方。

阳光透过舷窗落下来，在小臂上投下暖光。他慢慢收拾好纷乱的思绪，把赛场里的经验记在心里。飞机向着目的地稳步飞去，等落地之后，这段属于赛场的旅程就画上句号，他又要回到熟悉的轨道里，继续沉淀、继续打磨自己。



问：请问ljnljn现在大致处于哪个行政市（flag格式为PCTF{xx省xx市}，如PCTF{江苏省南京市}）


<a href="/Download/WpCTF/Comp/P26/Os/t6.zip" download>
    文件
</a>

#### 答案
PCTF{江西省上饶市}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/6.png" alt="" style="max-width: 80%; height: auto;">

注意到B-5792

结合上文，11月16日返程的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/7.png" alt="" style="max-width: 80%; height: auto;">

有两班

由于是从厦门飞的，肯定是向北，阳光无法从右侧照入，说明下午，说明是MF8105这一班

位置高于云，位于平流层，也就是说7km以上

题目说平稳滑行，那应该没有过大的起伏

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/8.png" alt="" style="max-width: 80%; height: auto;">这一段最可能

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Os/9.png" alt="" style="max-width: 80%; height: auto;">

三个市：上饶 南平 鹰潭

