---
title: Misc - Week4
status: draft
pubDate: 2026-11-23
type: Misc
tags:
- text-steganography
- unicode
- homoglyphs
- xor
- minecraft
- log-analysis
- fabric
- gcm
- sha256
---
### 01 A\
#### 题目
致敬最不会营销、最清白、最尊重版权、最不会蒸馏、最严于律己宽于待人、最喜欢给用户发福利、最不喜欢把模型降智给用户限流、最安全、最稳定、最透明、最便宜、最喜欢人工维护、最不会全程让AI工作然后出岔子只会甩锅、最不会侵犯用户隐私然后倒打一耙限制蒸馏、最喜欢修bug然后补偿用户损失、最见的别人家好、最喜欢公平竞争、最坦诚、最团结、最讨厌装神弄鬼、最不读取时区域名、最不用邮件追踪ip的Anthropic

参考文献： [https://mp.weixin.qq.com/s/VMpbAfijuW6qjVRrR23qlw?scene=1&click_id=110799555](https://mp.weixin.qq.com/s/VMpbAfijuW6qjVRrR23qlw?scene=1&click_id=110799555)

<a href="/Download/WpCTF/Comp/P26/Mi/Anthropic-stego.zip" download>
    文件
</a>

#### 答案
**PCTF{Anthr0pic_i5_****💩****}**

#### 过程
孩子们这期是不是有点太隐晦了（）claude大小姐发力了（）

结合文档就知道要干啥了（）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/1.png" alt="" style="max-width: 80%; height: auto;">

这里也有对应的函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/2.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/3.png" alt="" style="max-width: 80%; height: auto;">

也就是说

\u0027 - 00

\u2019 - 01

\u02BC - 10

\u02B9 - 11

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/4.png" alt="" style="max-width: 80%; height: auto;">

vscode已经提示我了，英文撇号不对

```python
from pathlib import Path
import base64
import re

base = Path(__file__).resolve().parent

log = base / "Anthropic-stego" / "session-2026-07-02.log"
dict = {"'": "00", "’": "10", "ʼ": "01", "ʹ": "11"}
parts = []

sbits = []
for line in log.read_text(encoding="utf-8").splitlines():
    pattern = r'\[.*?\]\s*✻\s*(.+)'
    m = re.search(pattern, line)
    
    if m:
        str = m.group(1)

        for c in str:
            b = dict.get(c)

            if b:
                sbits.append(b)

sbits = "".join(sbits)

bits = int(sbits, 2).to_bytes((len(sbits) + 7) // 8, "big")
print(bits)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/5.png" alt="" style="max-width: 80%; height: auto;">

会得到一串乱码

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/6.png" alt="" style="max-width: 80%; height: auto;">

随后跟暗广（bushi）91异或



### 02 zzy2357的麦块大冒险（7）
#### 题目（动态）
11 月 18 日那天，有人在服务器上折腾了整整一晚。

他到底想干什么？他最后停在哪儿？



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

<a href="/Download/WpCTF/Comp/P26/Mi/console-2026-11-18.log.gz" download>
    文件
</a>

#### 答案
PCTF{2d28f559-71ba-4c06-a859-2d7fd62aa46a}

#### 过程
我直接尝试找了tp指令（既然控制台都开了不会真有人赶路吧（））

大部分都是真正玩家的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/7.png" alt="" style="max-width: 80%; height: auto;">

（比方说这就是我的）

而且众多坐标都是熟悉的位置（也就是那个基岩房子）

或者是有人-忘记打了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/8.png" alt="" style="max-width: 80%; height: auto;">

（如图（））

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/9.png" alt="" style="max-width: 80%; height: auto;">

欸此处看到了osint里面那位的名字

而且不是通过别的ip输入的，很有可能就是目标

最终还查询了一个方块的data，还是脚下的，也符合题目描述

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/10.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/11.png" alt="" style="max-width: 80%; height: auto;">

### 03 zzy2357的麦块大冒险（8）
#### 题目（动态）
塔顶的箱子里躺着一本书，书里有一串暗号。

他在客户端上打过补丁，用来和这台服务器说一些不想被旁人听见的话。

装上它，进服。你会看到它一遍遍尝试握手，然后一遍遍失败。

因为模组里带的那串暗号是假的，真正的暗号就在塔里。

此题请和ljnljn的日常生活（7）一起完成



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

<a href="/Download/WpCTF/Comp/P26/Mi/pctf-final-1.0.0.jar" download>
    文件
</a>

#### 答案
#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/12.png" alt="" style="max-width: 80%; height: auto;">

首先这是个fabric模组

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/13.png" alt="" style="max-width: 80%; height: auto;">

注册了个命令，/pctffinal <key>

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/14.png" alt="" style="max-width: 80%; height: auto;">  
（要干嘛）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/15.png" alt="" style="max-width: 80%; height: auto;">

也就是说直接tp <玩家名> -940 88 -192即可

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/16.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/17.png" alt="" style="max-width: 80%; height: auto;">

这个是Osint - Week4 #01的
<a href="./posintw4#01-ljnljn的日常生活7">
    Osint - Week4 #01
</a>

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/18.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/19.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/20.png" alt="" style="max-width: 80%; height: auto;">

得到iv、data

```python
iv = 0x3356814a6591c5f5abc932dd
data = 0x62d94911b475a33730dac533ec3fff79e86dad7ccc26dda894eb
```

iv 12位，鉴定为GCM

那么还缺key

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/21.png" alt="" style="max-width: 80%; height: auto;">

```python
from hashlib import sha256

print( (sha256(b"pctf-final-v1OLD_TOWER_KEEPS_THE_LAST_WORD:data")).hexdigest() )
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/22.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/23.png" alt="" style="max-width: 80%; height: auto;">

