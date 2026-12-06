---
title: Misc - Week4
status: published
pubDate: 2026-12-01
type: Misc
tags:
- Unicode steganography
- apostrophe variants
- bit encoding
- log parsing
- regex
- XOR cipher
- Base64
- USB HID
- endpoint filtering
- gamepad input
- keyboard HID
- long-press deduplication
- layout mapping
- archive password
- Minecraft server
- command history
- teleport coordinates
- block data query
- cross-challenge reference
- Fabric mod
- AES-GCM
- SHA-256 key derivation
- IV
- nonce
- localStorage
- browser console
- five-win streak
- Stronghold Protocol
- game state
- JavaScript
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

```python
bits = int(sbits, 2).to_bytes((len(sbits) + 7) // 8, "big")

result = bytes(b ^ 91 for b in bits)
print(result)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/7.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/8.png" alt="" style="max-width: 80%; height: auto;">

### 02 gamepad
#### 题目
手中的手柄突然开始乱动


<a href="/Download/WpCTF/Comp/P26/Mi/Gamepad_Service_v2.zip" download>
    文件
</a>

#### 答案
PCTF{g4m3p4d_h1d_pr0f1le_sw1tch}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/9.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/10.png" alt="" style="max-width: 80%; height: auto;">

帧4说了，手柄的输入是0x81 endpoint，键盘是0x82

那就筛usb.endpoint_address == 0x81，先看手柄的输入

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/11.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/12.png" alt="" style="max-width: 80%; height: auto;">

会发现这里只有这两处会变

第一处0x0133会发现是按序增长的，也就是说没啥关系，第二处两处分别存在0001、0002、0004、0008、1000、2000这几种情况，分别对应 上下左右AB

0000代表啥也没按，也就是说，连续的相等的数代表长按了一次，仅能计算一次

因此按顺序读出来分别是

左 下 A 右 右 右 右 上 A 左 下 下 A 左 下 A B 左 左 左 左 A 左 左 左 左 下 下 A 右 右 右 右 右 A 左 左 A 左 左 A 左 左 左 下 下 A B 右 下 下 A 右 右 右 右 右 下 下 A 左 下 A 左 左 左 左 A 

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/13.png" alt="" style="max-width: 80%; height: auto;">

结合键盘，发现输入的是

p4d_route_73

发现能解压了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/14.png" alt="" style="max-width: 80%; height: auto;">

另一个文件layout就是个对照表

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/15.png" alt="" style="max-width: 80%; height: auto;">

按一下只给一次输入，长按也视作一次

现在查看键盘的输入

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/16.png" alt="" style="max-width: 80%; height: auto;">

还是一样，在第二行第13、15分别对应shift跟输入的字符的映射，跟layout对照一下就行了

PCTF{g4m3p4d_h1d_pr0f1le_sw1tch}

### 03 zzy2357的麦块大冒险（7）
#### 题目
11 月 18 日那天，有人在服务器上折腾了整整一晚。

他到底想干什么？他最后停在哪儿？



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

#### 答案
PCTF{2d28f559-71ba-4c06-a859-2d7fd62aa46a}

#### 过程
我直接尝试找了tp指令（既然控制台都开了不会真有人赶路吧（））

大部分都是真正玩家的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/17.png" alt="" style="max-width: 80%; height: auto;">

（比方说这就是我的）

而且众多坐标都是熟悉的位置（也就是那个基岩房子）

或者是有人-忘记打了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/18.png" alt="" style="max-width: 80%; height: auto;">

（如图（））

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/19.png" alt="" style="max-width: 80%; height: auto;">

欸此处看到了osint里面那位的名字

而且不是通过别的ip输入的，很有可能就是目标

最终还查询了一个方块的data，还是脚下的，也符合题目描述

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/20.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/21.png" alt="" style="max-width: 80%; height: auto;">

### 04 zzy2357的麦块大冒险（8）
#### 题目
塔顶的箱子里躺着一本书，书里有一串暗号。

他在客户端上打过补丁，用来和这台服务器说一些不想被旁人听见的话。

装上它，进服。你会看到它一遍遍尝试握手，然后一遍遍失败。

因为模组里带的那串暗号是假的，真正的暗号就在塔里。

此题请和ljnljn的日常生活（7）一起完成



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

#### 答案
#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/22.png" alt="" style="max-width: 80%; height: auto;">

首先这是个fabric模组

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/23.png" alt="" style="max-width: 80%; height: auto;">

注册了个命令，/pctffinal <key>

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/24.png" alt="" style="max-width: 80%; height: auto;">  
（要干嘛）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/25.png" alt="" style="max-width: 80%; height: auto;">

也就是说直接tp ArTI_HMYL -940 88 -192即可

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/26.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/27.png" alt="" style="max-width: 80%; height: auto;">

这个是Osint - Week4 #01的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/28.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/29.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/30.png" alt="" style="max-width: 80%; height: auto;">

得到iv、data

```python
iv = 0x3356814a6591c5f5abc932dd
data = 0x62d94911b475a33730dac533ec3fff79e86dad7ccc26dda894eb
```

iv 12位，鉴定为GCM

那么还缺key

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/31.png" alt="" style="max-width: 80%; height: auto;">

```python
from hashlib import sha256

print( (sha256(b"pctf-final-v1OLD_TOWER_KEEPS_THE_LAST_WORD:data")).hexdigest() )
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/32.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/33.png" alt="" style="max-width: 80%; height: auto;">

### 05 谁卫？？
#### 题目（动态）
打了这么久的 PCTF ，是时候休息一下来几把轻松愉快的卫戍协议了~祝你玩得开心！

链接：[http://challenge1.pctf.top:3000/](http://challenge1.pctf.top:3000/)

（感谢开源项目：[https://github.com/Rovekars/Stronghold-Protocol-plugin](https://github.com/Rovekars/Stronghold-Protocol-plugin)）

#### 答案
flag{73b06a3b-c54e-4b80-ba4b-8ca724c9c69a}

#### 过程
（我说能想到舟多半有arc的参团（bushi），此结论由最开始的舞萌题跟太鼓题推出（））

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/34.png" alt="" style="max-width: 80%; height: auto;">

5连胜拿flag

直接开一轮最简单的

打完之后可以这样确认

F12 控制台

```javascript
JSON.parse(localStorage.getItem('sp.mod.five-streak'))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/35.png" alt="" style="max-width: 80%; height: auto;">

如图就是累计了1

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/36.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/37.png" alt="" style="max-width: 80%; height: auto;">

连胜会在上方显示出来的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Mi/38.png" alt="" style="max-width: 80%; height: auto;">



