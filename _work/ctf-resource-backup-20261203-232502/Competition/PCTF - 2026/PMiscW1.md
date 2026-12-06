---
title: Misc - Week1
status: published
pubDate: 2026-12-01
type: Misc
tags:
- traffic-analysis
- dns
- icmp
- base64
- base65536
- base-conversion
- core-values-encoding
- minecraft
- nbt
- zip
- password-cracking
- steghide
- unicode
- windows-forensics
- registry
- powershell
- event-log
- ransomware
- image-steganography
- lsb
- qrcode-repair
---
### 01 Ez4N6(I)
#### 题目
Fulusoul Studio 的一台财务跳板机在退役前被入侵。机器随后被格式化过三次，磁盘上什么都没留下，DigiForensics 应急响应专家到场后，找到了退役当天交换机旁路抓取的一份流量记录。

入侵者没有接触业务数据，也没有横向移动。他们在机器上停留了十九分钟。

那入侵者到底从这台机器上带走了什么？


<a href="/Download/WpCTF/Comp/P26/Mi/ez4n6-1.pcap" download>
    文件
</a>

#### 答案
flag{xfil_9c31_4a7v_PC7F}

#### 过程
先看有啥协议

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/1.png" alt="" style="max-width: 80%; height: auto;">

统计 - 协议分级，会看到有三个：UDP下面的DNS（因为UDP这里只有一个）、TCP、ICMP

TCP那里稍微看了看啥也没有，只有显示发了啥的声明

然后去查dns，看看是否会借着域名直接把数据发过去

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/2.png" alt="" style="max-width: 80%; height: auto;">

于是注意到119跟121两条，后面跟了两串16进制

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/3.png" alt="" style="max-width: 80%; height: auto;">

flag残片1份

flag{xfil_9c31

然后去看icmp

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/4.png" alt="" style="max-width: 80%; height: auto;">

注意到有俩包不大一样

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/5.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/6.png" alt="" style="max-width: 80%; height: auto;">

俩data尝试提取出来

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/7.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/8.png" alt="" style="max-width: 80%; height: auto;">

得到碎片3、4

### 02 it is so easy
#### 题目
soeasy，oeasy，easy，asy，sy，y。它们的长度分别为654321哦。

```plain
asysyasysysoeasysyasyasyysysoeasyoeasyeasyasyeasysyasysysyeasysyasyeasysoeasysyasysysyasysoeasyasyeasysoeasyasysysoeasysyasyysyasyeasysyoeasyoeasysyasysoeasyeasyasysyeasyasysoeasy
```

#### 答案
PCTF{17_15_S03@5y}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/9.png" alt="" style="max-width: 80%; height: auto;">

由题转化为

323262331265434232242346232236346326231234255236432436

```python
codes = {
    "y": 1,
    "sy": 2,
    "a": 3,
    "e": 4,
    "o": 5,
    "so": 6,
}

results = []
i = 0
while i < len(cipher):
    key = cipher[i:i+2] if cipher[i] == "s" else cipher[i]
    n = codes[key]
    results.append(str(n))
    i += n

print("".join(results))
```

我这里使用了字典来转化

先试了16进制，没反应，然后试了ascii，也不对

然后就将所有位 - 1然后测试6进制（因为长度正好是3的倍数，而6进制一般也是3个数）

发现输出出来的十进制数字十分熟悉，遂意识到是ascii

```python
cipher = "asysyasysysoeasysyasyasyysysoeasyoeasyeasyasyeasysyasysysyeasysyasyeasysoeasysyasysysyasysoeasyasyeasysoeasyasysysoeasysyasyysyasyeasysyoeasyoeasysyasysoeasyeasyasysyeasyasysoeasy"

codes = {
    "y": 1,
    "sy": 2,
    "a": 3,
    "e": 4,
    "o": 5,
    "so": 6,
}

results = []
i = 0
while i < len(cipher):
    key = cipher[i:i+2] if cipher[i] == "s" else cipher[i]
    n = codes[key]
    results.append(n)
    i += n

results = [str(i - 1) for i in results]

senarys = []
while len(results):
    senarys.append(int("".join(results[:3]), 6))
    results = results[3:]

print("".join([chr(s) for s in senarys]))

```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/10.png" alt="" style="max-width: 80%; height: auto;">

### 03 lnnn的公考学习
#### 题目
lnnn在学习公考的过程中看到了65536个字符的编码


<a href="/Download/WpCTF/Comp/P26/Mi/lnnn.txt" download>
    文件
</a>

#### 答案
#### 过程
题目说了65536（）

那就先还原成编码，然后base65536解

```python
from pathlib import Path
import base65536

path = Path(__file__).resolve().parent / "lnnn.txt"
text = path.read_text(encoding="utf-8").strip()


raw = base65536.decode(text)
decoded = raw.decode("utf-8")

print(decoded)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/11.png" alt="" style="max-width: 80%; height: auto;">

平等富强自由和谐平等自由自由公正法治诚信民主公正友善公正公正友善爱国公正友善爱国公正友善爱国平等诚信平等和谐民主公正敬业公正友善平等和谐和谐平等诚信平等和谐平等法治自由法治平等公正自由法治敬业法治诚信和谐

于是我一开始想的是直接按照社会主义核心价值观拆出来，分别对应0 - b

```python
codes = {
    "富强": "0",
    "民主": "1",
    "文明": "2",
    "和谐": "3",
    "自由": "4",
    "平等": "5",
    "公正": "6",
    "法治": "7",
    "爱国": "8",
    "敬业": "9",
    "诚信": "a",
    "友善": "b",
}

results = []
for i in range(0, len(decoded), 2):
    key = decoded[i:i+2]
    results.append(codes[key])

results.pop(-1)
data = "".join(results)

print(bytes.fromhex(data))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/12.png" alt="" style="max-width: 80%; height: auto;">

并不对，而且甚至还弹出一位才正常，证明肯定不是这么转化的，但是又把PCTF解出来了，证明方向没错

那就可能是超过10的部分处理不对

诚信后面会跟平等，那么有可能是诚信代表后面一个加10

友善不可能是加11，因为后面会跟爱国(8)，因此也不可能是平方，目前不知道友善是多少可以去试试

```python
from pathlib import Path
import base65536

path = Path(__file__).resolve().parent / "lnnn.txt"
text = path.read_text(encoding="utf-8").strip()


raw = base65536.decode(text)
decoded = raw.decode("utf-8")

codes = {
    "富强": "0",
    "民主": "1",
    "文明": "2",
    "和谐": "3",
    "自由": "4",
    "平等": "5",
    "公正": "6",
    "法治": "7",
    "爱国": "8",
    "敬业": "9",
    "诚信": "a",
    "友善": "b",
}

results = []
cx = False
ys = False
for i in range(0, len(decoded), 2):
    key = decoded[i:i+2]
    n = codes[key]

    if n == "a":
        cx = True
        continue
    elif n == "b":
        ys = True
        continue
    elif cx:
        cx = False
        n = hex(int(n) + 10)[2:]
    elif ys:
        ys = False
        n = hex(int(n) + 6)[2:]

    results.append(n)


data = "".join(results)

print(bytes.fromhex(data))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/13.png" alt="" style="max-width: 80%; height: auto;">

试了友善 = 6对了

### 04 zzy2357的麦块大冒险（1）
#### 题目
服务器地址：challenge2.pctf.top:25565



zzy2357曾经是迷你世界的玩家，在沙盒方块的纷争尘埃落定之后，他选择踏入Minecraft的世界，去寻找藏在方块里的秘密。当年那场漫长的版权风波落幕之时，管理员把记录着最终真相的领取码小心劈成了两半，分别藏在了活的服务器世界，与封存的旧存档之中。



生存部分：来到这片方块大陆，你需要在基地旁砍下 16 个原木，前往兑换处找到樵夫，换取一本泛黄的书。



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。


<a href="/Download/WpCTF/Comp/P26/Mi/%E9%81%97%E5%BC%83%E6%9C%8D%E5%8A%A1%E5%99%A8%E5%AD%98%E6%A1%A3.zip" download>
    文件
</a>

#### 答案
#### 过程
版本1.20.1

进去看书，说有个樵夫

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/14.png" alt="" style="max-width: 80%; height: auto;">

那就去砍点橡木原木

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/15.png" alt="" style="max-width: 80%; height: auto;">

书中说

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/16.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/17.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/18.png" alt="" style="max-width: 80%; height: auto;">

那就去下载下来那个存档看看

解压文件放在\.minecraft\versions\1.20.1\saves下面，然后就会发现加载不出来，仔细看看就会发现这个存档文件是有缺失的，缺少了region地形等等文件

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/19.png" alt="" style="max-width: 80%; height: auto;">

（正常世界文件）

既然说在末影箱里面，那就直接看玩家nbt就行了，里面有一份玩家nbt（我这里把玩家nbt复制出来放到别的世界里面去了）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/20.png" alt="" style="max-width: 80%; height: auto;">

现在知道后半段是6F2A了

前半段在物品栏

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/21.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/22.png" alt="" style="max-width: 80%; height: auto;">

可以从\versions\fabric 1.20.1\logs\latest.log中找到字符串

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/23.png" alt="" style="max-width: 80%; height: auto;">

### 05 zzy2357的麦块大冒险（2）
#### 题目
服务器地址：challenge2.pctf.top:25565



顺着主路一直往东走，路的尽头立着一间门卫室，厚重的铁闸紧紧闭锁，蛮力根本无法撬开。



这里的门卫不认别的，只认纸做的凭证。拿到凭证，才能继续向前探寻秘密。



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

#### 答案
PCTF{06a29cc4-d414-4bf2-b99e-2a8b2f135856}

#### 过程
边上有个箱子能交互

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/24.png" alt="" style="max-width: 80%; height: auto;">

但是会发现交互不了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/25.png" alt="" style="max-width: 80%; height: auto;">

其实这里如果时间充裕的话可以尝试拿tnt爆破开来或者活塞推开，因为其禁止破坏禁止放置的方式不是基于方块位置而是玩家位置（限制不完全等于完全不限制）

懒得找纸所以写了个模组自动打开（开放世界开放的解（））

也可以用活塞强行破开

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/26.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/27.png" alt="" style="max-width: 80%; height: auto;">

这里记得不要用红石块用侦测器，不然后面门打不开，或者把后面的垫材换成活版门等能通过的方块

旁边地下就有一片岩浆池可以直接浇筑法进地狱

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/28.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/29.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/30.png" alt="" style="max-width: 80%; height: auto;">

### 06 小灰灰的情感故事（1）-小灰灰的礼物
#### 题目
小灰灰送你的礼物，看看有什么秘密吧


<a href="/Download/WpCTF/Comp/P26/Mi/%E5%B0%8F%E7%81%B0%E7%81%B0%E7%9A%84%E6%83%85%E6%84%9F%E6%95%85%E4%BA%8B%EF%BC%881%29.zip" download>
    文件
</a>

#### 答案
PCTF{xhh_a11_f@mi1y_h@3_b33n_400+}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/31.png" alt="" style="max-width: 80%; height: auto;">

依旧504B0304（zip头文件），misc不得不品的一环

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/32.png" alt="" style="max-width: 80%; height: auto;">

发现需要密码，说是生日

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/33.png" alt="" style="max-width: 80%; height: auto;">

passware kit神力

得到密码1118

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/34.png" alt="" style="max-width: 80%; height: auto;">

给照片设置了密码，似乎是图片隐写，尝试steghide

```bash
steghide extract -sf flag.jpg
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/35.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/36.png" alt="" style="max-width: 80%; height: auto;">

要干嘛

注意到都是emoji，本来想找规律填空的，但发现找不出来

既已知开头是PCTF，那不妨尝试把emoji的utf+8减一下试试

```python
raw = "🍐🍃🍔🍆🏯🎽🎛🍸🍨🍨🍟🍡🌱🌱🍟🍦🍀🍭🍩🌱🍹🍟🍨🍀🌳🍟🍢🌳🌳🍮🍟🌴🌰🌰🌫🏯🎽🎝"

uni = [ord(c) for c in raw]

delta = uni[0] - ord("P") 
result = bytes(u - delta for u in uni)

print(result.decode("utf-8"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/37.png" alt="" style="max-width: 80%; height: auto;">

欸值得注意的是，这里面的括号是中文字符，得改成英文字符（）

### 07 狐狸留下的痕迹-1
#### 题目（动态）
周一早上 8:03，佛克斯刀哥挤完地铁，脑子里还想着昨天昏天暗地打了一天的游戏。 直到他来到工位，按下开机键—— 桌面壁纸变成了一只咧嘴笑的狐狸，文档图标全变成灰色。 佛克斯刀哥发出尖锐的爆鸣声：“我的资料！！！！！” 然后抓起电话找 IT。IT 只说了一句："别动。等我。" 两个小时后，一块磁盘镜像摆在面前。佛克斯刀哥就坐在旁边，端着一杯已经凉了的豆浆，请你帮帮佛克斯刀哥，你告诉他：到底发生了什么。 链接: [https://pan.baidu.com/s/1YhWjQPVcoeBWjCZztiP-9g?pwd=wtyt](https://pan.baidu.com/s/1YhWjQPVcoeBWjCZztiP-9g?pwd=wtyt)

#### 答案
flag{160b8ea5-7a7f-4c46-a25e-7bcdefe8560c}

#### 过程
报表打不开，桌面和壁纸也变了。先查清这是谁的电脑，以及哪些文件受了影响。

##### 剧情 现场调查
佛克斯刀哥点过一张免费的输入法皮肤，回到工位时却发现文件打不开了。你接过工作站镜像与同次抓包，先确认主机、账户、网络端点，再统计受损文件、核对勒索说明和壁纸。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### A01 先给这台工作站拍张"证件照"：它的完整计算机名是什么？（镜像里的 Windows 系统信息、注册表都能找到）
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/38.png" alt="" style="max-width: 80%; height: auto;">

注册表位于\Windows\System32\config\SYSTEM

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/39.png" alt="" style="max-width: 80%; height: auto;">

导出SYSTEM跟日志，用registry explorer打开

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/40.png" alt="" style="max-width: 80%; height: auto;">

得到名称

DESKTOP-ILIH8HO

##### A02 桌面上那些打不开的文件，属于哪位 Windows 用户？去镜像的用户目录看看，提交账户名。
那就看是哪个用户的桌面出问题了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/41.png" alt="" style="max-width: 80%; height: auto;">

位于\Users\FOXDOG\Desktop

有两个fox

那就说明用户是FOXDOG

##### A03 在抓包中关联皮肤首页访问、后续文件下载和控制连接，确认这三类活动共同的客户端 IPv4 地址。
过滤http.request

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/42.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/43.png" alt="" style="max-width: 80%; height: auto;">

都是192.168.133.129

##### A04 先看皮肤首页那次 HTTP 请求——把首页内容发回来的服务器，IP 和端口是多少？（IP:端口）
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/44.png" alt="" style="max-width: 80%; height: auto;">

192.168.133.1:8765

##### A05 接着看后续 HTTP 下载：程序、DLL 和狐狸壁纸图像是从哪台服务器取得的？提交服务器 IP:端口。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/45.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/46.png" alt="" style="max-width: 80%; height: auto;">

192.168.133.1:9999

##### A06 除了 HTTP，还有一条不一样的控制连接。它第一次连的是哪个服务端 IP:端口？
既然要找非thhp，不妨从tcp开始找

既已知src是192.168.133.129，不妨找找第一次握手

过滤ip.src == 192.168.133.129 && tcp.flags.syn == 1 && tcp.flags.ack == 0

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/47.png" alt="" style="max-width: 80%; height: auto;">

可以看到，第一次非http是192.168.133.1:11456，因为端口8765就是上面连接https的

##### A07 检查受损文档的文件名，并与桌面勒索说明交叉核对：加密后统一追加了什么后缀？保留开头的点。
02有截图

.fox

##### A08 桌面上多了一份"教你怎么办"的说明文件，它的完整文件名是什么？（保留扩展名）
依旧02

HOW_TO_BACK.txt

##### A09 打开那份说明，里面有一串受害者 ID。按小写十六进制提交。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/48.png" alt="" style="max-width: 80%; height: auto;">

D0392950BD8A1D50

##### A10 统计 A02 用户桌面及其所有子文件夹中，后缀为 A07 的现存普通文件数量。只统计镜像当前分配的文件，不计已删除记录、文件夹、快捷方式和勒索说明。
```python
from pathlib import Path

base = Path(__file__).resolve().parent

times = 0
for file in base.rglob("*.fox"):
    times += 1

print(times)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/49.png" alt="" style="max-width: 80%; height: auto;">

39

##### A11 回到桌面最外层，有一份原本是 Excel 的报表也被加密了。它在镜像里的完整文件名是什么？
见02

报表.xlsx.fox

##### A12 桌面壁纸也被换成了狐狸图。查受害账户的 Windows 壁纸设置，提交 WallPaper 项所指向的完整本地路径。注意填写实际设置的文件，不是抓包里的下载文件名
这里查看\Users\FOXDOG\NTUSER.DAT该注册表

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/50.png" alt="" style="max-width: 80%; height: auto;">

位于ROOT\Control Panel\Desktop

得到文件路径

C:\Users\FOXDOG\AppData\Local\Temp\fox.bmp

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/51.png" alt="" style="max-width: 80%; height: auto;">

### 08 狐狸留下的痕迹-2
#### 题目（动态）
和1使用同一个附件。

#### 答案
#### 过程
第一次执行被系统拦住了。沿日志和命令历史，找出后续的策略变更与清理线索。

##### 剧情 操作痕迹
镜像里留下了一次脚本执行受阻的记录。佛克斯刀哥凑过来：“既然被拦住了，后来怎么还是出事了？”你准备对照错误日志与命令历史，查清两次尝试之间发生了什么。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### B1 镜像记录了首次尝试执行 fox.ps1 时的策略拦截错误。到 PowerShell Operational 日志中定位这条 4100 事件，提交 EventRecordID（记录号，不是事件 ID）。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/52.png" alt="" style="max-width: 80%; height: auto;">

找这个文件，位于\Windows\System32\winevt\Logs

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/53.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/54.png" alt="" style="max-width: 80%; height: auto;">

可以看到，eventrecordid是58

##### B2 结合 B1 错误与 PowerShell 命令历史，定位被拦截的 fox.ps1，提交它的完整本地路径。
见B1图2下方

C:\ProgramData\SogouInput\cache\urlcache\fox.ps1

##### B3 在首次受阻与再次尝试之间，命令历史记录了执行策略变更。Set-ExecutionPolicy 指定的新策略名称是什么？
去看powershell历史

\Users\FOXDOG\AppData\Roaming\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/55.png" alt="" style="max-width: 80%; height: auto;">

Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope LocalMachine

前后各有一次执行fox

因此策略就是RemoteSigned

##### B4 B3 的策略变更作用于哪个 Scope？提交命令中指定的作用范围名称。
见上

LocalMachine

##### B5 命令历史中的清理逻辑规定：仅当脚本返回成功且处理文件数大于零时，才先改名再删除。提交 Rename-Item 的目标文件名（不含目录）。本题只问命令内容，不把历史中出现命令本身当作执行成功的证明。
还是上面那个文件

```plain
$p='C:\ProgramData\SogouInput\cache\urlcache\fox.ps1';$n='c4a7b19e2f0d4c36a8b57e1d9f620ac3';$o=& $p -Roots 'C:\Users\FOXDOG\Desktop','C:\Users\FOXDOG\Documents';$o;if($o -match 'FOXFANG done\..*files=[1-9]\d*'){Rename-Item -LiteralPath $p -NewName $n -ErrorAction Stop;Remove-Item -LiteralPath (Join-Path (Split-Path $p) $n) -Force -ErrorAction Stop}else{throw '执行结果异常，脚本已保留供检查'}
```

可以看到先给n赋值，然后Rename-Item -LiteralPath $p -NewName $n，使用了n

n是c4a7b19e2f0d4c36a8b57e1d9f620ac3

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/56.png" alt="" style="max-width: 80%; height: auto;">

### 09 草神喜欢拼图喵
#### 题目
要是能找个人来玩玩看就好了

<a href="/Download/WpCTF/Comp/P26/Mi/b@ima0yei.rar" download>
    文件
</a>

#### 答案
PCTF{QR_n0_no_m@ybe_1s_3@sy_mak@}

#### 过程
神秘治愈女发力了（bushi）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/57.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/58.png" alt="" style="max-width: 80%; height: auto;">

随波逐流一把梭，整出来一个文件

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/59.png" alt="" style="max-width: 80%; height: auto;">

是一串base64

```python
import base64
from pathlib import Path

data = "iVBORw0KGgoAAAANSUhEUgAAAR0AAAEdCAAAAAAUAeynAAADtklEQVR4nO3d0YoaMQBA0bH4/7+8fZCy7TBzmzSxW+g5j+qoXIKEEDOP4ziO4+P44XGMGb1i/nWfHhfP9mOjn3v1aVe+Db7u/6ROUaeoU54DP1Arv3/zv8Wj32X3s1eMnaJOUaeoU9Qp6hR1ijpFnTK6YvGyZ9Vg/tlRoysdVjB2UKeoU9Qp6hR1ijpFnaJOOa8rj85jrx5bufbqivlv1awr76VOUaeoU9Qp6hR1ijpFnfJ8HMefzCJH9b6M0c9d2athZ9y7qFPUKeoUdYo6RZ2iTlGnPD6OY20+efmuF+8yuq589Q1Wru1v1Yydok5Rp6hT1CnqFHWKOkWd8hx4zcp/qvfMckf/s7ey1/mKsVPUKeoUdYo6RZ2iTlGnqFNec+X5VdiVVd0Vo2vD82vIV4ydok5Rp6hT1CnqFHWKOkWd8ppT7j6F4vz+d58xf8Xop13x37691CnqFHWKOkWdok5Rp6hTznPl8zO/et9Z9/M7nJ16/9XUKeoUdYo6RZ2iTlGnqFPOM8k9q7+792Ds3pFsrryDOkWdok5Rp6hT1CnqFHXK/X7l+ZXZlRny+/ZEr8yzjZ2iTlGnqFPUKeoUdYo6RZ1yvwdj5LrfXzv/uk8rV+zZuWzsFHWKOkWdok5Rp6hT1CnqlPs9GPevubP7RObd1zpfeS91ijpFnaJOUaeoU9Qp6pT7czBW9jis7HBeeWz0m44ydoo6RZ2iTlGnqFPUKeoUdcrcvUjm9/7umfmu3J9khbFT1CnqFHWKOkWdok5Rp6hTXnPlldMlVma5/bnz32rPDPmTsVPUKeoUdYo6RZ2iTlGnqFOep+nlylnF82cfj85t5//lt4exU9Qp6hR1ijpFnaJOUaeoU56P4/iTOev8fuDd52XsXkO+YuwUdYo6RZ2iTlGnqFPUKeqU87rypz2z0vfdleRvMHaKOkWdok5Rp6hT1CnqFHXK83biuudeeXvOOX7fLotm7BR1ijpFnaJOUaeoU9Qp6pTH7X7llT3C8/cE+bt7K0YZO0Wdok5Rp6hT1CnqFHWKOmVuxXb33HbPKcjvY+wUdYo6RZ2iTlGnqFPUKeqU15lx77v/9J6dHF/F2CnqFHWKOkWdok5Rp6hT1Cnne5FczXL3rCaP3svvX2LsFHWKOkWdok5Rp6hT1CnqlPN+ZX5m7BR1ijpFnaJOUaeoU9Qp6hR1ijpFnaJOUaeoU9Qp6hR1ijpFnaJOUaeoU9Qp6hR1ijpFnaJOUaeoU9Qp6hR1ijpFnaJOUaeoU74DfyWYMPmM6YIAAAAASUVORK5CYII="

data.strip().replace("\n", "").replace("\r", "")

img = base64.b64decode(data)

path = Path(__file__).resolve().parent
with open(path / "output.png", "wb") as f:
    f.write(img)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/60.png" alt="" style="max-width: 80%; height: auto;">

得到一个二维码残片

既然如此那就尝试去看看三个颜色的信道看看是不是会有什么东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/61.png" alt="" style="max-width: 80%; height: auto;">

结果发现只是小草（？）

那怀疑一下是否是隐写，仅修改了最低位

```python
image = Image.open(base / "QQQ.png")
pixels = np.array(image)

for i, name in enumerate("RGB"):
    bits = pixels[:, :, i] & 1
    visible = bits * 255

    Image.fromarray(visible).save(base / f"lsb_{name}.png")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/62.png" alt="" style="max-width: 80%; height: auto;">

好了剩下3片都出来了，记得给三张出来的图反个色

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/63.png" alt="" style="max-width: 80%; height: auto;">

但是现在扫会发现还是扫不出来

注意看就能发现，二维码版本跟格式信息缺失，因此需要修复二维码

这里引用一下[https://blog.csdn.net/qq_60429504/article/details/153047502](https://blog.csdn.net/qq_60429504/article/details/153047502)的内容

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/64.png" alt="" style="max-width: 80%; height: auto;">

对照我们这份二维码就能发现，版本信息跟格式信息都是缺的

这里二维码版本是8（整张拼图的二维码区域是 570×570 像素，每格是 10×10 像素，所以有 57×57 格，去掉四周各 4 格的留白，正文是 49×49 格，二维码边长 = 21 + 4 × (版本 - 1)，因此版本 = 8）

```python
from pathlib import Path
from PIL import Image, ImageOps
import numpy as np
from pyzbar.pyzbar import decode

base = Path(__file__).resolve().parent

image = Image.open(base / "未标题-1.png").convert("L")
image = image.crop((35, 35, 605, 605))

pixels = np.array(image)
modules = pixels[5::10, 5::10] < 128
original = modules[4:-4, 4:-4]
```

先把二维码读进去，让true代表黑false代表白

然后开始先补充已知的版本信息

版本8对应的信息是001000010110111100

也就是说，比方说右上左边那部分就是

0 0 1

1 1 1

0 1 1

0 1 0

0 0 0

1 0 0

左下上方就是

0 1 0 0 0 1

0 1 1 1 0 0

1 1 1 0 0 0

```python
matrix = original.copy()

version_pattern = [
    [0, 0, 1],
    [1, 1, 1],
    [0, 1, 1],
    [0, 1, 0],
    [0, 0, 0],
    [1, 0, 0],
]

for y in range(6):
    for x in range(3):
        bit = version_pattern[y][x]

        matrix[y, 38 + x] = bit
        matrix[38 + x, y] = bit
```

于是就能把版本信息补好了，然后是格式信息

格式信息干俩事：

纠错等级：4 种

掩码编号：8 种

也就是说一共32种可能

```python
format_table = [
    0x5412, 0x5125, 0x5E7C, 0x5B4B,
    0x45F9, 0x40CE, 0x4F97, 0x4AA0,
    0x77C4, 0x72F3, 0x7DAA, 0x789D,
    0x662F, 0x6318, 0x6C41, 0x6976,
    0x1689, 0x13BE, 0x1CE7, 0x19D0,
    0x0762, 0x0255, 0x0D0C, 0x083B,
    0x355F, 0x3068, 0x3F31, 0x3A06,
    0x24B4, 0x2183, 0x2EDA, 0x2BED,
]
```

分别填入这两处：左上定位框右侧、下侧；右上定位框下侧、左下定位框右侧

```python
positions1 = (
    [(8, y) for y in range(6)]
    + [(8, 7), (8, 8), (7, 8)]
    + [(x, 8) for x in range(5, -1, -1)]
)

positions2 = (
    [(x, 8) for x in range(48, 40, -1)]
    + [(8, y) for y in range(42, 49)]
)
```

然后，把固定黑格设置为黑

```python
matrix[size - 8, 8] = True
```

当然，这里就是

```python
matrix[41, 8] = True
```

也就是说就是

```python
positions1 = ([(8, y) for y in range(6)] + [(8, 7), (8, 8), (7, 8)] + [(x, 8) for x in range(5, -1, -1)])

positions2 = ([(x, 8) for x in range(48, 40, -1)] + [(8, y) for y in range(42, 49)])

format_table = [
    0x5412, 0x5125, 0x5E7C, 0x5B4B,
    0x45F9, 0x40CE, 0x4F97, 0x4AA0,
    0x77C4, 0x72F3, 0x7DAA, 0x789D,
    0x662F, 0x6318, 0x6C41, 0x6976,
    0x1689, 0x13BE, 0x1CE7, 0x19D0,
    0x0762, 0x0255, 0x0D0C, 0x083B,
    0x355F, 0x3068, 0x3F31, 0x3A06,
    0x24B4, 0x2183, 0x2EDA, 0x2BED,
]

for cand in range(len(format_table)):
    format_bits = format_table[cand]

    for i in range(15):
        bit = (format_bits >> i) & 1

        x, y = positions1[i]
        matrix[y, x] = bit

        x, y = positions2[i]
        matrix[y, x] = bit

        matrix[41, 8] = True
```

然后全部输出出来看看哪个能扫出来

```python
        pixels = (~matrix).astype(np.uint8) * 255

        pixels = np.pad(pixels, 4, constant_values=255)

        output = Image.fromarray(pixels)

        output = output.resize((pixels.shape[1] * 10, pixels.shape[0] * 10), Image.Resampling.NEAREST)

        output.save(base / "qr" / f"candidate_{cand}.png")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/65.png" alt="" style="max-width: 80%; height: auto;">

欸6扫出来了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/66.png" alt="" style="max-width: 80%; height: auto;">

base64解一下就行

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W1/Mi/67.png" alt="" style="max-width: 80%; height: auto;">

#### 代码（并非一把梭，需要图片）
```python
from pathlib import Path
from PIL import Image, ImageOps
import numpy as np
from pyzbar.pyzbar import decode

base = Path(__file__).resolve().parent

image = Image.open(base / "未标题-1.png").convert("L")
image = image.crop((35, 35, 605, 605))

pixels = np.array(image)
modules = pixels[5::10, 5::10] < 128
original = modules[4:-4, 4:-4]

matrix = original.copy()

version_pattern = [
    [0, 0, 1],
    [1, 1, 1],
    [0, 1, 1],
    [0, 1, 0],
    [0, 0, 0],
    [1, 0, 0],
]

for y in range(6):
    for x in range(3):
        bit = version_pattern[y][x]

        matrix[y, 38 + x] = bit
        matrix[38 + x, y] = bit



positions1 = ([(8, y) for y in range(6)] + [(8, 7), (8, 8), (7, 8)] + [(x, 8) for x in range(5, -1, -1)])

positions2 = ([(x, 8) for x in range(48, 40, -1)] + [(8, y) for y in range(42, 49)])

format_table = [
    0x5412, 0x5125, 0x5E7C, 0x5B4B,
    0x45F9, 0x40CE, 0x4F97, 0x4AA0,
    0x77C4, 0x72F3, 0x7DAA, 0x789D,
    0x662F, 0x6318, 0x6C41, 0x6976,
    0x1689, 0x13BE, 0x1CE7, 0x19D0,
    0x0762, 0x0255, 0x0D0C, 0x083B,
    0x355F, 0x3068, 0x3F31, 0x3A06,
    0x24B4, 0x2183, 0x2EDA, 0x2BED,
]

for cand in range(len(format_table)):
    format_bits = format_table[cand]

    for i in range(15):
        bit = (format_bits >> i) & 1

        x, y = positions1[i]
        matrix[y, x] = bit

        x, y = positions2[i]
        matrix[y, x] = bit

        matrix[41, 8] = True


        pixels = (~matrix).astype(np.uint8) * 255

        pixels = np.pad(pixels, 4, constant_values=255)

        output = Image.fromarray(pixels)

        output = output.resize((pixels.shape[1] * 10, pixels.shape[0] * 10), Image.Resampling.NEAREST)

        output.save(base / "qr" / f"candidate_{cand}.png")
```

