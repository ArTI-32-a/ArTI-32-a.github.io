---
title: Misc - Week3
status: published
pubDate: 2026-12-01
type: Misc
tags:
- png-repair
- text-steganography
- zero-width-characters
- stegcloak
- lz77
- audio-steganography
- image-steganography
- silenteye
- zipcrypto
- known-plaintext-attack
- minecraft
- rcon
- traffic-analysis
- tcp-reassembly
- xor
- base64
- windows-forensics
- event-log
- powershell
- vshell
- aes-gcm
- aes-cbc
- ransomware-recovery
---
### 01 ljn的命名牌
#### 题目
ljn玩mc翻宝箱时，翻到一个命名牌，他赶紧给村民命名grumm，村民立马颠倒过来了。ljn转念一想，这样命名了一个png文件，并做了一些小戏法，一切都upsidedown了


<a href="/Download/WpCTF/Comp/P26/Mi/grumm.grumm" download>
    文件
</a>

#### 答案
PCTF{f337_70_h3@d}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/1.png" alt="" style="max-width: 80%; height: auto;">

png文件，后面紧跟着就是DNEI，也就是图片结尾的IEND完全反转了

```python
from pathlib import Path

base = Path(__file__).resolve().parent

raw = (base / "grumm.txt").read_bytes()
SIG = b"\x89PNG\r\n\x1a\n"

fixed = SIG + raw[8:][::-1]
(base / "fixed.png").write_bytes(fixed)
```

但是反转完后会发现还是打不开

重新看hex

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/2.png" alt="" style="max-width: 80%; height: auto;">

会发现应该立刻接在后面的IHDR中间夹杂了一段不该出现的东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/3.png" alt="" style="max-width: 80%; height: auto;">

多了这么一行

删掉

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/4.png" alt="" style="max-width: 80%; height: auto;">

### 02 ljn的密信
#### 题目
借用ljn的能力，看看ljn想告诉你什么吧。


<a href="/Download/WpCTF/Comp/P26/Mi/ljn%E7%9A%84%E5%AF%86%E4%BF%A1.zip" download>
    文件
</a>

#### 答案
PCTF{LJN_h@5_A_51L3n7_ey3}

#### 过程
mikudayo!（）

打开txt就会发现一堆不可见字符

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/5.png" alt="" style="max-width: 80%; height: auto;">

```python
from pathlib import Path

base = Path(__file__).resolve().parent

print(repr((base / "silent_eye_full.txt").read_text(encoding="utf-8")))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/6.png" alt="" style="max-width: 80%; height: auto;">

确实是一堆啊

看看都有谁

```python
text = (base / "silent_eye_full.txt").read_text(encoding="utf-8")

hidden = [ch for ch in text if unicodedata.category(ch) == "Cf"]

for ch, count in Counter(hidden).items():
    print(f"\\u{ord(ch):04X} {unicodedata.name(ch)} * {count}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/7.png" alt="" style="max-width: 80%; height: auto;">

然后看看每一段都有谁

```python
for i, paragraph in enumerate(text.split("\n\n"), 1):
    counts = Counter(ch for ch in paragraph if unicodedata.category(ch) == "Cf")
    print(f"{i} - ", {f"U+{ord(ch):04X}": n for ch, n in counts.items()})
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/8.png" alt="" style="max-width: 80%; height: auto;">

也就是说，'U+200C', 'U+200D', 'U+FEFF', 'U+202C'，这些只在第一段出现

先尝试用4进制解一解看看能不能出来点东西

```python
from pathlib import Path
from collections import Counter
import unicodedata
from itertools import groupby, permutations

base = Path(__file__).resolve().parent

text = (base / "silent_eye_full.txt").read_text(encoding="utf-8")

hidden = [ch for ch in text if (unicodedata.category(ch) == "Cf") | (ch == "\n")]
hids = [list(g) for is_sep, g in groupby(hidden, key=lambda x: x == '\n') if not is_sep]
```

```python
para1 = []
for ch in hids[0]:
    match (ch):
        case "\u200C":
            para1.append("A")
        case "\u200D":
            para1.append("B")
        case "\ufeff":
            para1.append("C")
        case "\u202C":
            para1.append("D")
para1 = "".join(para1)

for cands_v in permutations("0123"):
    mapping = dict(zip("ABCD", cands_v))

    nums1 = ["".join([mapping[c] for c in para1[i:i + 8]]) for i in range(0, len(para1), 8)]
    strs1 = [chr(int(num, 4)) for num in nums1]

    print(f"{cands_v}: {repr("".join(strs1))}")
```

一开始是尝试直接解转化成bytes，发现解不出来东西（），遂决定每8个字节放一起

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/9.png" alt="" style="max-width: 80%; height: auto;">

欸0132解出来一个LZ77

然后看看后文

U+2060 - U+2064 以及 U+180E一共6种，是后三段所共有的

但是 \u200B 跟 \u200E 仅在第四段出现

不妨假设是0跟1

```python
para4 = []
for ch in hids[3]:
    match (ch):
        case "\u200B":
            para4.append("0")
        case "\u200E":
            para4.append("1")
para4 = "".join(para4)
num4 = int(para4, 2)
print((num4.to_bytes( (num4.bit_length() + 7 ) // 8, "big" )).decode("utf-16-be", errors='replace'))
```

能通过utf-16-be提取出来文字（这难道是一个个试出来的吗（））

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/10.png" alt="" style="max-width: 80%; height: auto;">

大概是在说上面那6个字符，有两个替换了剩下4个中最多出现两连的两个的两连

```python
para2 = []
for ch in (hids[1] + hids[2] + hids[3]):
    match (ch):
        case "\u2060":
            para2.append("A")
        case "\u2061":
            para2.append("B")
        case "\u2062":
            para2.append("C")
        case "\u2063":
            para2.append("D")
        case "\u2064":
            para2.append("E")
        case "\u180E":
            para2.append("F")
para2 = "".join(para2)

print(para2)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/11.png" alt="" style="max-width: 80%; height: auto;">

既然两连已经被替换了，那也就意味着两连不会再出现，C跟D的两连都有出现，也就意味着替换的不是C跟D

```python
s1 = para2.replace("E", "AA").replace("F", "BB")
s2 = para2.replace("E", "BB").replace("F", "AA")

for target in (s1, s2):
    print()
    body = target[2:]

    for cands_v in permutations("0123"):
        digits = body.translate(str.maketrans("ABCD", "".join(cands_v)))
        raw = bytes(int(digits[i:i+4], 4) for i in range(0, len(digits), 4))
        print("".join(cands_v), raw.hex(" "), raw)
```

这里去掉两位是因为这是 StegCloak 的规则，首先，位数是62位的4进制不可能正常按照8位一个字节全部用上拼成完整的数，只可能是有2位多余

这里面存在双写，很可能是利用了 StegClock ，这玩意会先读一个符号，知道替换规则，然后第二个符号决定加密模式

因此这里跳过前两个符号

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/12.png" alt="" style="max-width: 80%; height: auto;">

注意到3210这一行，开头有pw，形似lz77的格式，前面也提醒过，这里面有lz77（第一段的解压）

因此对这段密文用lz77解压

注意到suki，后面跟了c4 04，二进制是110 00100 00000100，110表示后一个字节记录回溯长度，00100表示复制4字节，后面的00000100表示回溯4字节  
后面c5 07同理

得到密码

sukisukidaisuki

（那很喜欢miku了（））

解压压缩包，得到一个术曲，挂到SilentEye里面去

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/13.png" alt="" style="max-width: 80%; height: auto;">

### 03 lx的勇者历险记
#### 题目
lx的勇者历险记


<a href="/Download/WpCTF/Comp/P26/Mi/%E5%8B%87%E8%80%85%E5%8E%86%E9%99%A9%E8%AE%B0.zip" download>
    文件
</a>

#### 答案
PCTF{Y0u_7ruly_D1d_I7_Br@ve_Per50n}

#### 过程
##### 新手村
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/14.png" alt="" style="max-width: 80%; height: auto;">

大量零宽字符

跟上一题一样

```python
from pathlib import Path
from collections import Counter
import unicodedata
from itertools import groupby, permutations

base = Path(__file__).resolve().parent

text = (base / "老年人的忠告.txt").read_text(encoding="utf-8")

for i, paragraph in enumerate(text.split("\n\n"), 1):
    counts = Counter(ch for ch in paragraph if unicodedata.category(ch) == "Cf")
    print(f"{i} - ", {f"U+{ord(ch):04X}": n for ch, n in counts.items()})
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/15.png" alt="" style="max-width: 80%; height: auto;">

第一段尝试4进制，第三段尝试2进制

```python
hids = [[ch for ch in paragraph if unicodedata.category(ch) == "Cf"] for paragraph in text.split("\n\n")]


para1 = []
for ch in hids[0]:
    match (ch):
        case "\u200C":
            para1.append("0")
        case "\u200D":
            para1.append("1")
        case "\u202C":
            para1.append("2")
        case "\ufeff":
            para1.append("3")
para1 = [int("".join(para1[i:i + 4]), 4) for i in range(0, len(para1), 4)]
# para1 = "".join(para1)
print(bytes(para1).decode("utf-16-be"))

para3 = []
for ch in hids[2]:
    match (ch):
        case "\u200B":
            para3.append("0")
        case "\u200C":
            para3.append("1")
para3 = "".join(para3)
num3 = int(para3, 2)
bytes3 = num3.to_bytes((num3.bit_length() + 7) // 8, "big")
print(bytes3.decode("utf-8"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/16.png" alt="" style="max-width: 80%; height: auto;">

那去看看音频

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/17.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/18.png" alt="" style="max-width: 80%; height: auto;">

U0hSMU1QX01JQU9NSUFPTU1BTw==

SHR1MP_MIAOMIAOMMAO

##### 勇者之剑
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/19.png" alt="" style="max-width: 80%; height: auto;">

打包大小 - 总大小为12，也就是说，加密方式ZipCrypto；存储方式是Store

并且我们知道第一个文件是图片

其前16个字节是固定的

89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52（文件头、IHDR长度（13）、IHDR）

那么已知明文攻击，启动！

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/20.png" alt="" style="max-width: 80%; height: auto;">

解得图片

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/21.png" alt="" style="max-width: 80%; height: auto;">

高度不正确，那去看看完整的图片

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/22.png" alt="" style="max-width: 80%; height: auto;">

得到残片1

PCTF{Y0u_

##### 魔法师
根据文本，要音频隐写提取，前面提取出来一个密码，能直接解出来

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/23.png" alt="" style="max-width: 80%; height: auto;">

得到一张芙莉莲

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/24.png" alt="" style="max-width: 80%; height: auto;">

看RGB，得到残片2

7ruly_D1d

##### 希望之花
第三段是个docx

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/25.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/26.png" alt="" style="max-width: 80%; height: auto;">

然后我就把整段复制进去，一点一点删，直到hope的时候解出来了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/27.png" alt="" style="max-width: 80%; height: auto;">

残片3：

_I7_Br@v

##### 魔王
（捧腹大笑）

用SilentEye读jpg

然后反复试错吧

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/28.png" alt="" style="max-width: 80%; height: auto;">

残片4：

e_Per50n}

### 04 zzy2357的麦块大冒险（5）
#### 题目
主路往北，那个方向原本什么都没有。



现在多了一间完全封死的房间——地板、四壁、屋顶全是基岩，没有门， 也没法从缝里挤进去。外面挂着牌子：



[ 门禁 ]

名单上没有你

放行坐标

-575 64 609

旁边还有一张便签，字迹潦草：



他把口令埋了

往地下挖

挖到钻石再说

那台机器早就没人维护了，却还认他的口令。



第一步：把口令挖出来

服务器地下有矿脉。挖到钻石矿，你会拿到一本他留下的书。



第二步：连上控制台

书里写着端口和口令。



连上去你先敲 help——它会把还开放着的命令列给你看。



你会发现它只肯做一部分事：



传送、查在线、看方块数据，它都应

动方块的命令（setblock、fill 之类）一律回「权限不足」

第三步：交卷

help 列表最后那条，就是这台机器留给你的出口。



流程：进服先 /register <密码> <确认密码> <队伍Token>， 之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

#### 答案
PCTF{59aca190-78d7-4721-8668-fc651749e148}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/29.png" alt="" style="max-width: 80%; height: auto;">

如题，挖钻石

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/30.png" alt="" style="max-width: 80%; height: auto;">

得到一本书

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/31.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/32.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/33.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/34.png" alt="" style="max-width: 80%; height: auto;">

那么通过mcrcon即可获取控制台权限

mcrcon -H challenge2.pctf.top -P 25580 -p old_ops_2026

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/35.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/36.png" alt="" style="max-width: 80%; height: auto;">

对了补充一下

虽然这里把一堆指令都禁用了，但是并没有禁用execute，可以使用execute包装summon命令生成掉落物，并修改掉落物的nbt标签，来实现通过控制台获取物品

比方说可以这样获取一些逆天buff（）

```plain
execute at ArTI_HMYL run summon minecraft:item ~ ~1 ~ {Item:{id:"minecraft:potion",Count:1b,tag:{CustomPotionEffects:[{Id:10b,Amplifier:127b,Duration:-1},{Id:21b,Amplifier:127b,Duration:-1}]}}}
```

不写白名单而是写黑名单的下场（）

### 05 zzy2357的麦块大冒险（6）
#### 题目
箱子里只有一本书。

本题附件完成（5）后即可解锁。

流程：进服先 /register <密码> <确认密码> <队伍Token>，

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

#### 答案
PCTF{7672cc48-fbba-4e74-9f1d-96c0b0ab702c}

#### 过程
接上题

里面有一本书

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/37.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/38.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/39.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/40.png" alt="" style="max-width: 80%; height: auto;">

[https://ljnljn.lanzouu.com/iXm1a4gf2vod](https://ljnljn.lanzouu.com/iXm1a4gf2vod)

得到一个流量包

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/41.png" alt="" style="max-width: 80%; height: auto;">

每个包都一个样，data不同，全部的字节是：

```plain
12 00 fb 05 0b 6d 63 2e 70 63 74 66 2e 74 6f 70 63 dd 02 1c 00 0a 6f 6c 64 5f 70 6c 61 79 65 72 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 30 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 31 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 32 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 33 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 34 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 35 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 36 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 37 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 38 18 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 39 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 30 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 31 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 32 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 33 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 34 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 35 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 36 19 03 0a 6f 6c 64 5f 70 6c 61 79 65 72 0c e8 bf 98 e5 9c a8 e5 90 97 20 31 37 22 12 c0 82 c0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 b8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 b0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 a8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 a0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 98 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 90 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 88 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 80 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 78 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 70 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 68 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 60 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 58 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 50 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 48 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 40 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 38 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 30 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 28 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 20 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 18 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 10 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 08 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 82 00 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 f8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 f0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 e8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 e0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 d8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 d0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 c8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 c0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 b8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 b0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 a8 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 a0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 98 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 90 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 22 12 c0 81 88 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01 09 0f 00 00 00 00 65 53 f1 00 09 0f 00 00 00 00 65 53 f1 01 09 0f 00 00 00 00 65 53 f1 02 09 0f 00 00 00 00 65 53 f1 03 09 0f 00 00 00 00 65 53 f1 04 09 0f 00 00 00 00 65 53 f1 05 09 0f 00 00 00 00 65 53 f1 06 09 0f 00 00 00 00 65 53 f1 07 09 0f 00 00 00 00 65 53 f1 08 09 0f 00 00 00 00 65 53 f1 09 09 0f 00 00 00 00 65 53 f1 0a 09 0f 00 00 00 00 65 53 f1 0b 49 20 ff ff ff da 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff db 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff dc 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff dd 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff de 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff df 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff e0 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 49 20 ff ff ff e1 00 00 00 1e 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 18 17 0e 6f 6c 64 73 65 72 76 65 72 3a 68 69 6e 74 0f 1f 14 18 0f 19 6a 6a 14 17 0e 6f 6c 64 73 65 72 76 65 72 3a 68 69 6e 74 08 30 31 22 09 0f 00 00 00 00 65 53 f1 64 09 0f 00 00 00 00 65 53 f1 65 09 0f 00 00 00 00 65 53 f1 66
```

尝试翻译一下会发现一些字

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/42.png" alt="" style="max-width: 80%; height: auto;">

有一些东西十分规律，比方说这个old_player。。。的东西

比方说第一句

```plain
6f 6c 64 5f 70 6c 61 79 65 72 0b e8 bf 98 e5 9c a8 e5 90 97 20 31 18 03 0a 
```

可以尝试翻译成utf-8

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/43.png" alt="" style="max-width: 80%; height: auto;">

那就知道这里应该是玩家间对话了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/44.png" alt="" style="max-width: 80%; height: auto;">

后面这里也很有规律，都是22 12 c0 82开头然后一串东西

```plain
c0 82 c0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01
```

比方说这一段，意思就是

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/45.png" alt="" style="max-width: 80%; height: auto;">

```python
import struct

data = bytes.fromhex("c0 82 c0 00 00 00 00 00 40 50 00 00 00 00 00 00 40 83 58 00 00 00 00 00 00 00 00 00 00 00 00 00 01")
print(struct.unpack(">dddff?", data))
```

而后

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/46.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/47.png" alt="" style="max-width: 80%; height: auto;">

一直到-561截止

这里应该是x, y, z, 俩朝向， 是否接触地面

然后是12段

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/48.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/49.png" alt="" style="max-width: 80%; height: auto;">

```python
data = bytes.fromhex("00 00 00 00 65 53 f1 00")
print(struct.unpack(">q", data)[0])
```

从1700000000到1700000011

而后

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/50.png" alt="" style="max-width: 80%; height: auto;">

49 20 ff ff ff，8段

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/51.png" alt="" style="max-width: 80%; height: auto;">

应该是区块坐标，从(-38, 30)到(-31, 30)

```python
data = bytes.fromhex("ff ff ff da 00 00 00 1e")
print(struct.unpack(">ii", data))
```

然后就是提示

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/52.png" alt="" style="max-width: 80%; height: auto;">

提示的16进制分别是

6f 6c 64 73 65 72 76 65 72 3a 68 69 6e 74

08 30 31 22

最后还有3个整数1700000100、1700000101、1700000102

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/53.png" alt="" style="max-width: 80%; height: auto;">

那尝试处理一下提示

```python
hint1 = bytes.fromhex("0f 1f 14 18 0f 19 6a 6a")
hint2 = bytes.fromhex("08 30 31 22")

for i in range(256):
    print(f"{i}:")
    print(bytearray(h ^ i for h in hint1))
    print(bytearray(h ^ i for h in hint2))
    print()
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/54.png" alt="" style="max-width: 80%; height: auto;">

发现跟某些值异或完有点像base64

```python
import base64

hint1 = bytes.fromhex("0f 1f 14 18 0f 19 6a 6a")
hint2 = bytes.fromhex("08 30 31 22")

for i in range(256):
    try:
        print(f"{i}:")
        print(base64.b64decode(bytes(h ^ i for h in hint1)).decode("utf-8"))
        print(base64.b64decode(bytes(h ^ i for h in hint2)).decode("utf-8"))
        print()
    finally:
        continue
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/55.png" alt="" style="max-width: 80%; height: auto;">

发现90解成功了

PCAP-4F91

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/56.png" alt="" style="max-width: 80%; height: auto;">

### 06 狐狸留下的痕迹5
#### 题目（动态）
没有描述

#### 答案
flag{948b155b-11e7-48ee-a2cb-87a04c687d7a}

#### 过程
落地程序被写入了服务启动命令。继续核对安装事件与随后发起的重启。

##### 剧情 服务与重启
调查来到系统服务。先从镜像确认新服务的名称、命令和账户，再沿 System.evtx 找到安装记录与后续重启事件。“这些事，系统还真都记下了。”佛克斯刀哥说。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### E1 一个位于用户临时目录的程序被写进了新服务的启动命令。结合镜像里的服务配置和 System.evtx 的安装记录，服务名是什么？
F:\Windows\System32\winevt\Logs

去这里找System日志

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/57.png" alt="" style="max-width: 80%; height: auto;">

由于是新服务，在安装新服务时会注册7045事件

由于是临时目录，那找tmp文件夹就行了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/58.png" alt="" style="max-width: 80%; height: auto;">

GameUpdateSvc

##### E2 读一下 E1 服务的 ImagePath——它不是单个 exe，而是一整条带参数的命令。按服务配置原样提交（保留引号）。
见E1

C:\Windows\System32\cmd.exe /c "start C:\Users\FOXDOG\AppData\Local\Temp\7z.exe"

##### E3 在 System.evtx 里找到安装 E1 服务的那条事件，它的 EventRecordID（记录号）是多少？
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/59.png" alt="" style="max-width: 80%; height: auto;">

607

##### E4 这条安装事件写着服务用哪个账户运行，ServiceAccount 字段是什么？
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/60.png" alt="" style="max-width: 80%; height: auto;">

看AccountName

LocalSystem

##### E5 服务安装之后，System.evtx 中有一条 1074 事件记录了本机发起重启。查看这条事件中“发起重启的进程”，提交该进程的完整路径。事件里路径末尾括号中的计算机名不用填写。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/61.png" alt="" style="max-width: 80%; height: auto;">

1074一共就俩，看看就知道是哪个了

C:\Windows\SystemApps\Microsoft.Windows.StartMenuExperienceHost_cw5n1h2txyewy\StartMenuExperienceHost.exe

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/62.png" alt="" style="max-width: 80%; height: auto;">

### 07 狐狸留下的痕迹6
#### 题目（动态）
大结局啦，完结撒花，佛克斯刀哥感谢你~

#### 答案
#### 过程
解开控制通信，找回上传脚本，最后恢复那份打不开的报表。

##### 剧情 控制流量与恢复
最后的线索藏在控制连接里。你将从首次下发的数据恢复客户端，寻找协议与密钥线索，核对上线报告，再还原上传脚本并恢复报表。镜像没有完整脚本正文，这一步需要同时用到镜像与抓包。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### F01 在抓包中找到受害机与可疑控制端之间的 TCP 连接，重组服务端首次下发的大块应用层数据，去除 TCP 重传。该数据逐字节异或同一个值后可还原为 PE 文件。这个异或值是多少？两位十六进制，不加 0x。
ip.src == 192.168.133.1 && tcp.srcport == 11456 && tcp.len > 0

先定位这个ip跟端口（A06）

直接追踪流，显示为hex，这样就能直接重组了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/63.png" alt="" style="max-width: 80%; height: auto;">

```python
key = 0xd4 ^ ord("M")
print(chr(0xc3 ^ key))
print(f"{key:02x}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/64.png" alt="" style="max-width: 80%; height: auto;">

可执行文件开头必然是MZ，那异或一下就出来了

99

###### 提示1
分别重组 TCP 的两个方向，关注服务端到客户端的大块数据。按 TCP 序号处理重传，不能直接拼接抓包显示顺序。

###### 提示2
利用 PE 文件头的已知字节验证候选异或值，并进一步检查 PE 结构；不要只凭两个字符断言还原正确。

##### F02 用 F1 的异或值还原完整客户端 PE，提交其 SHA-256。计算对象是解码后的完整文件，不是某个 TCP 包，也不包含客户端发送的握手数据。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/65.png" alt="" style="max-width: 80%; height: auto;">

方向11456 -> 62231（看一下就知道是哪个方向了吧（）一个就40kb（））

原始数据另存为

```python
from pathlib import Path

base = Path(__file__).resolve().parent

raw = (base / "1").read_bytes()
exe = bytes(r ^ 0x99 for r in raw)

(base / "exe").write_bytes(exe)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/66.png" alt="" style="max-width: 80%; height: auto;">

检查一下对了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/67.png" alt="" style="max-width: 80%; height: auto;">

##### F03 上述控制连接先下发大块数据，随后持续传送加密短帧。结合 F1、F2 的结果，查找公开的同类协议分析，推测它最可能使用哪种控制框架；再参考该框架的配置格式，找出用于派生控制帧密钥的固定字符串。这个字符串是什么？提交原文，保留大小写。
总之我也不知道怎么搜（）

框架应该是VShell

[https://blog.nviso.eu/wp-content/uploads/2025/11/VShell.pdf#page=24](https://blog.nviso.eu/wp-content/uploads/2025/11/VShell.pdf#page=24)

这里写了，VShell会把密钥直接放在配置前面，是AES加密，密钥长度16，后面直接跟密文

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/68.png" alt="" style="max-width: 80%; height: auto;">

这里示例的开头是{"server"，不妨假设我们这里解出来的也是

那么就开始爆破密钥可能的位置

```python
from pathlib import Path
from Crypto.Cipher import AES

base = Path(__file__).resolve().parent

raw = (base / "exe").read_bytes()

for i in range(len(raw) - 31):
    key = raw[i:i + 16]
    block = raw[i + 16:i + 32]

    cipher = AES.new(key, AES.MODE_CBC, iv=key)
    plain = cipher.decrypt(block)

    if plain.startswith(b'{"server"'):
        print(i)

        break

else:
    print("null")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/69.png" alt="" style="max-width: 80%; height: auto;">

```python
from pathlib import Path
from Crypto.Cipher import AES

base = Path(__file__).resolve().parent

raw = (base / "exe").read_bytes()

i = 3905134

key = raw[i:i + 16]
block = raw[i + 16:i + 320]

cipher = AES.new(key, AES.MODE_CBC, iv=key)
plain = cipher.decrypt(block)

if plain.startswith(b'{"server"'):
    print(i)
    print(plain)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/70.png" alt="" style="max-width: 80%; height: auto;">

foxdog_s3cr3t_k3y_w000

###### 提示1
把首次下发方式和后续短帧的长度封装当作检索线索，与公开协议分析对照。单凭端口或“流量已加密”不足以确定框架。

###### 提示2
确定最可能的框架后，参考其配置提取方法寻找 `salt` 字段。本题提交派生密钥之前的字符串，不是 MD5 摘要或最终 AES 密钥。

##### F04 按客户端协议解密后续控制流量。按抓包时间排序，在同时含 ProcessName、UserName、OsName 的完整上线报告中，第一份的 ProcessName 是什么？
也就是说要找客户机向服务器的发送

刚刚是流5，那就看后续的流

tcp.stream > 5 && ip.src == 192.168.133.129 && ip.dst == 192.168.133.1 && tcp.dstport == 11456 && tcp.len > 0

流6

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/71.png" alt="" style="max-width: 80%; height: auto;">

```python
from pathlib import Path
from hashlib import md5
from Crypto.Cipher import AES

base = Path(__file__).resolve().parent

raw = (base / "6").read_bytes()

salt = "foxdog_s3cr3t_k3y_w000"
key = md5(salt.encode("utf-8")).hexdigest().encode("ascii")

p = 0
while p + 4 <= len(raw):
    n = int.from_bytes(raw[p:p + 4], "little")
    p += 4

    frame = raw[p:p + n]

    cipher = AES.new(key, AES.MODE_GCM, nonce=frame[:12])
    plain = cipher.decrypt_and_verify(frame[12:-16], frame[-16:])
    print(plain)
    p += n
```

前4位标定长度，然后帧的前12位是iv，后16位是tag，中间是正文

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/72.png" alt="" style="max-width: 80%; height: auto;">

SGWebRender.exe

流6就出来了

###### 提示1
先按 TCP 连接及方向重组字节流，再按应用层帧长度切分；一个 TCP 包不一定对应一个控制帧。

###### 提示2
依据客户端确认长度字段、nonce、密文和认证标签的边界。AES-GCM 认证成功后再解析明文；无需先统计整份抓包的帧数。

##### F05 继续按抓包时间查看下一份完整上线报告。其 ProcessName 是什么？
那就看7呗

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/73.png" alt="" style="max-width: 80%; height: auto;">

没东西，8

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/74.png" alt="" style="max-width: 80%; height: auto;">

日志

9、10没有

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/75.png" alt="" style="max-width: 80%; height: auto;">

7z.exe

##### F06 遍历整份抓包中的控制连接，包含后续重新建立的连接。最后一份完整上线报告的 UserName 是什么？提交 JSON 解码后的字段值，保留域/机构前缀与单个反斜杠。
最后一份是流15

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/76.png" alt="" style="max-width: 80%; height: auto;">

NT AUTHORITY\SYSTEM

##### F07 从解密后的控制台交互中定位首次尝试执行 fox.ps1 的错误，并与镜像中的 PowerShell 错误日志核对。系统返回的 PowerShell 异常类型是什么？只提交英文类型名。
刚刚看到日志了，流8，但是会发现并不对，里面只有7z.exe也就是下一个的

那就继续看看（毕竟肯定在5后面）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/77.png" alt="" style="max-width: 80%; height: auto;">

位于流13

用utf-8解码一下就看的很清楚了

PSSecurityException

##### F08 找到控制连接中向受害机上传 fox.ps1 的文件传输消息，还原原始脚本字节并计算 SHA-256。以文件内容为准，不对 JSON、Base64 文本或控制台显示内容计算。
在同一帧找服务端往客户端发的东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/78.png" alt="" style="max-width: 80%; height: auto;">

就这一坨东西

```python
b64data = "77u/W0NtZGxldEJpbmRpbmcoKV0NCnBhcmFtKA0KICAgIFtzdHJpbmdbXV0kUm9vdHMgPSBAKA0KICAgICAgICBbRW52aXJvbm1lbnRdOjpHZXRGb2xkZXJQYXRoKCdEZXNrdG9wJyksDQogICAgICAgIFtFbnZpcm9ubWVudF06OkdldEZvbGRlclBhdGgoJ015RG9jdW1lbnRzJykNCiAgICApLA0KICAgIFtzdHJpbmddJFdhbGxwYXBlclVybCAgPSAnaHR0cDovLzE5Mi4xNjguMTMzLjE6OTk5OS9mb3gucG5nJywNCiAgICBbc3RyaW5nXSRXYWxscGFwZXJQYXRoID0gIiRlbnY6VEVNUFxmb3gucG5nIiwNCiAgICBbc3dpdGNoXSREcnlSdW4NCikNCg0KJEVycm9yQWN0aW9uUHJlZmVyZW5jZSA9ICdTaWxlbnRseUNvbnRpbnVlJw0KDQokRXh0ICAgICAgPSAnLmZveCcNCiROb3RlTmFtZSA9ICdIT1dfVE9fQkFDSy50eHQnDQokUGFzcyAgICAgPSAnRk9YRE9HLU1vbmRheS1CbHVlcy0yMDI2Jw0KJFNhbHQgICAgID0gJ3NpbGVudC1za2luJw0KJEJ0YyAgICAgID0gJzEySk0zaEZmYXFENzhTSGVHenc0Vm5SSHdpRHRQMW1LWFknDQokQ29udGFjdCAgPSAnbnFvdXFydXhtNWhpa2RjbWUzbnQ1cnl2eGNmeWF6dmF2dTV4bmFweGw1aXdkZDd1bzJoeXB1aWQub25pb24nDQokU2tpcEV4dCAgPSBAKCcuZXhlJywgJy5kbGwnLCAnLnN5cycsICcuZHJ2JywgJy5sbmsnLCAnLmZveCcsICcubXNpJywgJy5tdWknKQ0KDQokc2hhID0gW1N5c3RlbS5TZWN1cml0eS5DcnlwdG9ncmFwaHkuU0hBMjU2XTo6Q3JlYXRlKCkNCiRLZXkgPSAkc2hhLkNvbXB1dGVIYXNoKFtTeXN0ZW0uVGV4dC5FbmNvZGluZ106OlVURjguR2V0Qnl0ZXMoJFBhc3MgKyAkU2FsdCkpDQoNCmZ1bmN0aW9uIEdldC1WaWN0aW1JZCB7DQogICAgJG1hYyA9IChHZXQtTmV0QWRhcHRlciAtRXJyb3JBY3Rpb24gU2lsZW50bHlDb250aW51ZSB8DQogICAgICAgICAgICBXaGVyZS1PYmplY3QgeyAkXy5NYWNBZGRyZXNzIH0gfA0KICAgICAgICAgICAgU2VsZWN0LU9iamVjdCAtRmlyc3QgMSkuTWFjQWRkcmVzcw0KICAgICRyYXcgPSAiJGVudjpDT01QVVRFUk5BTUV8JGVudjpVU0VSTkFNRXwkbWFjIg0KICAgICRoID0gW1N5c3RlbS5TZWN1cml0eS5DcnlwdG9ncmFwaHkuU0hBMjU2XTo6Q3JlYXRlKCkuQ29tcHV0ZUhhc2goDQogICAgICAgICAgICBbU3lzdGVtLlRleHQuRW5jb2RpbmddOjpVVEY4LkdldEJ5dGVzKCRyYXcpKQ0KICAgIHJldHVybiAoW0JpdENvbnZlcnRlcl06OlRvU3RyaW5nKCRoKSAtcmVwbGFjZSAnLScsICcnKS5TdWJzdHJpbmcoMCwgMTYpDQp9DQoNCmZ1bmN0aW9uIE5ldy1SYW5zb21Ob3RlKFtzdHJpbmddJGRpciwgW3N0cmluZ10kdmlkKSB7DQogICAgJHRleHQgPSBAIg0KPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09DQogICAgICAgICAgICAgICAgICAgICBGIE8gWCBGIEEgTiBHDQo9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT0NCuS9oOeahOaWh+S7tuW3suiiq+WKoOWvhuOAgg0KDQrmlofmoaPjgIHooajmoLzjgIHlm77niYfjgIHku6PnoIHigKbigKblroPku6zpg73ov5jlnKjvvIzlj6rmmK/ooqvmiJHku6zplIHotbfmnaXkuobjgIINCuWQjue8gOWPmOaIkOS6hiAkRXh044CC5rKh5pyJ5oiR5Lus55qE6ZKl5YyZ77yM6LCB5Lmf5omT5LiN5byA44CCDQoNCuaDs+aLv+WbnuWug+S7rO+8nw0KICAxKSDmlK/ku5ggMC41IEJUQyDliLDvvJokQnRjDQogIDIpIOWcqCAkQ29udGFjdCDmj5DkuqTkuIvpnaLov5nkuLIgSUQNCg0KICBJRDogJHZpZA0KDQrmj5DphpLkvaDvvJoNCiAgLSDkuI3opoHph43lkK/vvIzkuI3opoHljrsi5L+u5aSNIuWKoOWvhuebmA0KICAtIOS4jeimgeeUqOesrOS4ieaWueaBouWkjeW3peWFt++8iOS8muW9u+W6leW6n+aOieaWh+S7tu+8iQ0KICAtIDcyIOWwj+aXtuWQjuS7t+agvOe/u+WAje+8jOmAvuacn+WvhumSpemUgOavgQ0KDQrmiJHku6zor7Tor53nrpfor53jgILliKvmtarotLnml7bpl7TjgIINCumhuuS+v+ivtOS4gOWPpe+8jOS9oOahjOmdouS4iumCo+S7veaKpeihqOaIkeS7rOeci+S6huKAlOKAlOWBmuW+l+i/mOS4jeWmguS9oOeahOa4uOaIj+aIkOWwseOAgg0KPT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09DQoiQA0KICAgIFtTeXN0ZW0uSU8uRmlsZV06OldyaXRlQWxsVGV4dCgoSm9pbi1QYXRoICRkaXIgJE5vdGVOYW1lKSwgJHRleHQsDQogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIFtTeXN0ZW0uVGV4dC5FbmNvZGluZ106OlVURjgpDQp9DQoNCmZ1bmN0aW9uIEVuY3J5cHQtT25lKFtTeXN0ZW0uSU8uRmlsZUluZm9dJGYpIHsNCiAgICBpZiAoJFNraXBFeHQgLWNvbnRhaW5zICRmLkV4dGVuc2lvbi5Ub0xvd2VyKCkpIHsgcmV0dXJuICRmYWxzZSB9DQogICAgaWYgKCRmLk5hbWUgLWVxICROb3RlTmFtZSkgeyByZXR1cm4gJGZhbHNlIH0NCiAgICB0cnkgew0KICAgICAgICAkZGF0YSA9IFtTeXN0ZW0uSU8uRmlsZV06OlJlYWRBbGxCeXRlcygkZi5GdWxsTmFtZSkNCiAgICAgICAgJGFlcyAgPSBbU3lzdGVtLlNlY3VyaXR5LkNyeXB0b2dyYXBoeS5BZXNdOjpDcmVhdGUoKQ0KICAgICAgICAkYWVzLktleVNpemUgPSAyNTYNCiAgICAgICAgJGFlcy5LZXkgICAgID0gJEtleQ0KICAgICAgICAkYWVzLk1vZGUgICAgPSBbU3lzdGVtLlNlY3VyaXR5LkNyeXB0b2dyYXBoeS5DaXBoZXJNb2RlXTo6Q0JDDQogICAgICAgICRhZXMuUGFkZGluZyA9IFtTeXN0ZW0uU2VjdXJpdHkuQ3J5cHRvZ3JhcGh5LlBhZGRpbmdNb2RlXTo6UEtDUzcNCiAgICAgICAgJGFlcy5HZW5lcmF0ZUlWKCkNCiAgICAgICAgJGVuYyA9ICRhZXMuQ3JlYXRlRW5jcnlwdG9yKCkNCiAgICAgICAgJGN0ICA9ICRlbmMuVHJhbnNmb3JtRmluYWxCbG9jaygkZGF0YSwgMCwgJGRhdGEuTGVuZ3RoKQ0KDQogICAgICAgICRvdXQgPSBOZXctT2JqZWN0IGJ5dGVbXSAoJGFlcy5JVi5MZW5ndGggKyAkY3QuTGVuZ3RoKQ0KICAgICAgICBbQXJyYXldOjpDb3B5KCRhZXMuSVYsIDAsICRvdXQsIDAsICRhZXMuSVYuTGVuZ3RoKQ0KICAgICAgICBbQXJyYXldOjpDb3B5KCRjdCwgMCwgJG91dCwgJGFlcy5JVi5MZW5ndGgsICRjdC5MZW5ndGgpDQoNCiAgICAgICAgaWYgKC1ub3QgJERyeVJ1bikgew0KICAgICAgICAgICAgW1N5c3RlbS5JTy5GaWxlXTo6V3JpdGVBbGxCeXRlcygkZi5GdWxsTmFtZSwgJG91dCkNCiAgICAgICAgICAgIFtTeXN0ZW0uSU8uRmlsZV06Ok1vdmUoJGYuRnVsbE5hbWUsICRmLkZ1bGxOYW1lICsgJEV4dCkNCiAgICAgICAgfQ0KICAgICAgICByZXR1cm4gJHRydWUNCiAgICB9IGNhdGNoIHsNCiAgICAgICAgcmV0dXJuICRmYWxzZQ0KICAgIH0NCn0NCg0KZnVuY3Rpb24gR2V0LVdhbGxwYXBlckZpbGUoW3N0cmluZ10kdXJsLCBbc3RyaW5nXSRvdXQpIHsNCiAgICBpZiAoLW5vdCAkdXJsKSB7IHJldHVybiB9DQogICAgdHJ5IHsNCiAgICAgICAgKE5ldy1PYmplY3QgU3lzdGVtLk5ldC5XZWJDbGllbnQpLkRvd25sb2FkRmlsZSgkdXJsLCAkb3V0KQ0KICAgIH0gY2F0Y2gge30NCn0NCg0KZnVuY3Rpb24gU2V0LVdhbGxwYXBlcihbc3RyaW5nXSRpbWcpIHsNCiAgICBpZiAoLW5vdCAoVGVzdC1QYXRoIC1MaXRlcmFsUGF0aCAkaW1nKSkgeyByZXR1cm4gfQ0KDQogICAgJHVzZSA9ICRpbWcNCiAgICB0cnkgew0KICAgICAgICBBZGQtVHlwZSAtQXNzZW1ibHlOYW1lIFN5c3RlbS5EcmF3aW5nIC1FcnJvckFjdGlvbiBTdG9wDQogICAgICAgICRwaWMgPSBbU3lzdGVtLkRyYXdpbmcuSW1hZ2VdOjpGcm9tRmlsZSgkaW1nKQ0KICAgICAgICAkYm1wID0gW1N5c3RlbS5JTy5QYXRoXTo6Q2hhbmdlRXh0ZW5zaW9uKCRpbWcsICcuYm1wJykNCiAgICAgICAgJHBpYy5TYXZlKCRibXAsIFtTeXN0ZW0uRHJhd2luZy5JbWFnaW5nLkltYWdlRm9ybWF0XTo6Qm1wKQ0KICAgICAgICAkcGljLkRpc3Bvc2UoKQ0KICAgICAgICAkdXNlID0gJGJtcA0KICAgIH0gY2F0Y2gge30NCg0KICAgIGlmICgtbm90ICgnV2luMzIuU1BJJyAtYXMgW3R5cGVdKSkgew0KICAgICAgICBBZGQtVHlwZSAtTmFtZXNwYWNlIFdpbjMyIC1OYW1lIFNQSSAtTWVtYmVyRGVmaW5pdGlvbiBAJw0KW0RsbEltcG9ydCgidXNlcjMyLmRsbCIsIFNldExhc3RFcnJvcj10cnVlKV0NCnB1YmxpYyBzdGF0aWMgZXh0ZXJuIGJvb2wgU3lzdGVtUGFyYW1ldGVyc0luZm8odWludCBhLCB1aW50IGIsIHN0cmluZyBjLCB1aW50IGQpOw0KJ0AgLUVycm9yQWN0aW9uIFNpbGVudGx5Q29udGludWUNCiAgICB9DQogICAgW1dpbjMyLlNQSV06OlN5c3RlbVBhcmFtZXRlcnNJbmZvKDB4MDAxNCwgMCwgJHVzZSwgMykgfCBPdXQtTnVsbA0KfQ0KDQokdmlkICAgPSBHZXQtVmljdGltSWQNCiR0b3RhbCA9IDANCg0KZm9yZWFjaCAoJHJvb3QgaW4gJFJvb3RzKSB7DQogICAgaWYgKC1ub3QgKFRlc3QtUGF0aCAtTGl0ZXJhbFBhdGggJHJvb3QpKSB7IGNvbnRpbnVlIH0NCiAgICAkaGl0ID0gMA0KICAgIEdldC1DaGlsZEl0ZW0gLUxpdGVyYWxQYXRoICRyb290IC1SZWN1cnNlIC1GaWxlIC1FcnJvckFjdGlvbiBTaWxlbnRseUNvbnRpbnVlIHwNCiAgICAgICAgRm9yRWFjaC1PYmplY3Qgew0KICAgICAgICAgICAgaWYgKEVuY3J5cHQtT25lICRfKSB7ICR0b3RhbCsrOyAkaGl0KysgfQ0KICAgICAgICB9DQogICAgaWYgKCRoaXQgLWd0IDAgLWFuZCAtbm90ICREcnlSdW4pIHsNCiAgICAgICAgTmV3LVJhbnNvbU5vdGUgJHJvb3QgJHZpZA0KICAgIH0NCn0NCg0KaWYgKC1ub3QgJERyeVJ1bikgew0KICAgIGlmICgkV2FsbHBhcGVyVXJsKSB7IEdldC1XYWxscGFwZXJGaWxlICRXYWxscGFwZXJVcmwgJFdhbGxwYXBlclBhdGggfQ0KICAgIGlmIChUZXN0LVBhdGggLUxpdGVyYWxQYXRoICRXYWxscGFwZXJQYXRoKSB7IFNldC1XYWxscGFwZXIgJFdhbGxwYXBlclBhdGggfQ0KICAgIFdyaXRlLU91dHB1dCAiRk9YRkFORyBkb25lLiBpZD0kdmlkIGZpbGVzPSR0b3RhbCINCn0NCg=="

from base64 import b64decode
from hashlib import sha256

scr = b64decode(b64data, validate=True)

print(sha256(scr).hexdigest())
```

不能扔给srk，不然乱码会被重新编译

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/79.png" alt="" style="max-width: 80%; height: auto;">

f4db87d196f744fd6b95258bb587204d7ed928183f2266e808728d539b8f87b1

###### 提示1
解密出控制帧不代表已经取得完整文件。按客户端的消息结构继续重组文件传输内容，并排除其他类型消息。

###### 提示2
对上传消息的文件内容进行 Base64 解码；如果分块传输，应按协议顺序还原。保存原始字节，不更改编码、BOM 或换行。

##### F09 静态阅读 F8 还原的脚本，按其密钥派生逻辑计算实际用于加密文件的 AES 密钥。将密钥的原始字节写成连续的 64 位小写十六进制。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/80.png" alt="" style="max-width: 80%; height: auto;">

如图

```python
from hashlib import sha256

key = sha256(("FOXDOG-Monday-Blues-2026" + "silent-skin").encode("utf-8")).digest()
print(key.hex())
```

c7a5dd86e5d9875b8ede5773a0e79fed2295935cc4bc8180d4b5bc1b9de96da5

###### 提示1
先确认脚本中口令材料与盐的拼接顺序、字符编码，再确认摘要算法。这里的文件加密密钥与控制流量密钥不同。

##### F10 从受害用户桌面提取一份被加密的 Excel 报表副本。根据 F8 脚本确认文件布局，提取副本中的 IV，按字节顺序提交连续的 32 位小写十六进制。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/81.png" alt="" style="max-width: 80%; height: auto;">

如图

把iv copy到out开头，把ct copy到out后面

也就是说iv就在开头

```python
from pathlib import Path

from hashlib import sha256

base = Path(__file__).resolve().parent

data = (base / "报表.xlsx.fox").read_bytes()
print(data[:16].hex())
```

56e40dff9ca611c97bd6162182cf3bf0

###### 提示1
阅读脚本写出加密文件的顺序，区分 IV 与密文；不要把 IV 重复送入解密器。

##### F11 使用 F8 脚本规定的密钥、AES 模式、填充方式和文件布局，恢复报表副本。提交解密并去除填充后、尚未经表格软件重新保存的完整 XLSX 文件 SHA-256。
```python
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from hashlib import sha256

base = Path(__file__).resolve().parent

key = sha256(("FOXDOG-Monday-Blues-2026" + "silent-skin").encode("utf-8")).digest()

data = (base / "报表.xlsx.fox").read_bytes()

cipher = AES.new(key, AES.MODE_CBC, iv = data[:16])
xlsx = unpad(cipher.decrypt(data[16:]), AES.block_size)

print(sha256(xlsx).hexdigest())
(base / "bb.xlsx").write_bytes(xlsx)
```

483d07310286aebee601765838c281594dcccf34a3be4fae3fd8da3a38ff8513

###### 提示1
依照脚本处理文件头、密文和填充，再检查恢复结果是否为有效 XLSX。若能打开但哈希不一致，检查是否被软件重新保存。

##### F12 恢复出的工作簿里留有一段给调查者的留言。读取第一个工作表 A8 单元格中的六位数字，完成最后的交付核验。可使用表格软件或静态解析工作簿内容。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/82.png" alt="" style="max-width: 80%; height: auto;">

你牛大了，那我这么辛辛苦苦找了半天找了啥我请问你（恼）

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Mi/83.png" alt="" style="max-width: 80%; height: auto;">

