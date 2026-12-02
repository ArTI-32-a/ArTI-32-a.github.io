---
title: Misc - Week2
status: published
pubDate: 2026-12-01
type: Misc
tags:
- zip
- zipcrypto
- known-plaintext-attack
- bkcrack
- base64
- minecraft
- resource-pack
- morse-code
- makabaka
- image-processing
- blockchain
- ethereum
- smart-contract
- xor
- windows-forensics
- browser-forensics
- sqlite
- traffic-analysis
- registry
- powershell
- uac-bypass
- prefetch
---
### 01 lnnn的110层套路
#### 题目
lnnn复习期间找到了据说大家都知道的一份神秘资料，可是里面有好多压缩包，该怎么办呢


<a href="/Download/WpCTF/Comp/P26/Mi/layer_001.zip" download>
    文件
</a>

#### 答案
PCTF{110_layers_zipcrypto_known_plaintext}

#### 过程
尝试解压就会发现，一层套一层的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/1.png" alt="" style="max-width: 80%; height: auto;">

那只能脚本解了

```python
from pathlib import Path
from io import BytesIO
import zipfile

base = Path(__file__).resolve().parent

curr = (base / "layer_001.zip").read_bytes()
output = base / "out.bin"


while zipfile.is_zipfile(BytesIO(curr)):

    try:
        with zipfile.ZipFile(BytesIO(curr)) as z:
            files = [info for info in z.infolist() if not info.is_dir()]

            info = files[0]
            curr = z.read(info)
            name = info.filename
    except:
        output.write_bytes(curr)
        print("err")
        break

output.write_bytes(curr)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/2.png" alt="" style="max-width: 80%; height: auto;">

也就是说有密码

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/3.png" alt="" style="max-width: 80%; height: auto;">

旁边说notice已经知道了，就是base64解码出来的东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/4.png" alt="" style="max-width: 80%; height: auto;">

并且，压缩方式是：

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/5.png" alt="" style="max-width: 80%; height: auto;">

加密但不压缩

那么就可以用已知明文攻击

```bash
bkcrack.exe -C out.zip -c notice.txt -p known.txt
```

known.txt就是已知明文

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/6.png" alt="" style="max-width: 80%; height: auto;">

得到三个可能密码，再测试

```bash
bkcrack.exe -C out.zip -k 11719cec ab67c662 af9f552c  -D op.zip
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/7.png" alt="" style="max-width: 80%; height: auto;">

### 02 zzy2357的麦块大冒险（3）
#### 题目（动态）
服务器的世界悄然发生了变化。从第二周开始，每一位踏入这片土地的冒险者，都会被自动分发一份特殊的资源包。



加载完毕之后，原本熟悉的界面透出一丝异样，一行文字看起来格格不入，这不只是画面显示上的差错，是有人悄悄改动了这里的字形。那些藏在资源包深处的内容，还封存着一段沉寂的声音，等待有人把它解开，寻找到通往下一步的线索。



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

#### 答案
PCTF{6f279f31-a082-4c34-839f-451887170376}

#### 过程
在\versions\fabric 1.20.1\server-resource-packs下面会有一个文件

用winhex打开会发现头部是504B0304也就是说是zip

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/8.png" alt="" style="max-width: 80%; height: auto;">

有个音频，是摩斯电码

.--.  .-  -.-.  -.-  -....-  .....  -...  .----  ---..

PACK-5B18

claim一下就好了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/9.png" alt="" style="max-width: 80%; height: auto;">

### 03 zzy2357的麦块大冒险（4）
#### 题目（动态）
着主路走过门卫室，往村落深处走，便能看见石匠简陋的工坊。石块堆在墙角，熔炉里余温未散，石匠平日里很少与人搭话，一心打磨石材。如果你想从他口中问到线索，得拿出足够的诚意 —— 亲手开采三十二块石头送给他，他才愿意把珍藏的旧书交到你的手上。



石匠没有直白透露任何地点，只是缓缓提起，很久以前，有个过客在离开这里之前，留下了一张记载秘密的图纸。过客怕图纸落入旁人手里，临走时只把一句咒文交给了石匠。只要读懂这段咒文，就能知晓图纸存放之处的门牌号，而咒文，就写在这本旧书之中。



流程：进服先 /register <密码> <确认密码> <队伍Token>（Token 在比赛页队伍卡片复制，如下图），

之后每次进服 /login <密码>；拿到领取码后用 /claim <领取码> 换取你自己队伍的 flag。

/flag 可查看已领取的 flag。

#### 答案
PCTF{49441109-5017-485f-a7d8-686f340a93da}

#### 过程
然后边上还有个石匠，去找他看看，拿石头换，他会给一本书

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/10.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/11.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/12.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/13.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/14.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/15.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/16.png" alt="" style="max-width: 80%; height: auto;">

好神秘的玛卡巴卡编码（）

```plain
咿呀巴卡轰哈姆达姆阿卡嗙
哈姆达姆阿卡嗙哈姆达姆阿
卡嗙轰哈姆达姆阿卡嗙哈姆
达姆阿卡嗙哈姆达姆阿卡嗙
轰伊卡阿卡噢伊卡阿卡噢轰
哈姆达姆阿卡嗙哈姆达姆阿
卡嗙轰妈个巴卡轰妈个巴卡
轰玛卡巴卡玛卡巴卡玛卡巴
卡玛卡巴卡轰玛卡巴卡玛卡
巴卡轰阿巴雅卡阿巴雅卡阿
巴雅卡轰玛卡巴卡玛卡巴卡
玛卡巴卡玛卡巴卡轰玛卡巴
卡玛卡巴卡轰

阿巴雅卡阿巴雅卡阿巴雅卡
轰玛卡巴卡玛卡巴卡玛卡巴
卡玛卡巴卡轰玛卡巴卡轰阿
巴雅卡阿巴雅卡阿巴雅卡轰
玛卡雅卡玛卡雅卡轰阿巴雅
卡阿巴雅卡阿巴雅卡阿巴雅
卡轰哈姆达姆阿卡嗙哈姆达
姆阿卡嗙哈姆达姆阿卡嗙哈
姆达姆阿卡嗙轰哈姆达姆阿
卡嗙哈姆达姆阿卡嗙哈姆达
姆阿卡嗙哈姆达姆阿卡嗙轰
伊卡阿卡噢轰

阿巴雅卡阿巴雅卡阿巴雅卡
阿巴雅卡轰阿巴雅卡阿巴雅
卡轰妈个巴卡轰达姆阿卡嗙
轰阿巴雅卡阿巴雅卡阿巴雅
卡轰咿呀呦轰达姆阿卡达姆
阿卡轰玛巴轰玛巴玛巴玛巴
轰咿呀呦轰咿呀巴卡轰咿呀
呦轰巴卡玛巴巴卡玛巴巴卡
玛巴巴卡玛巴轰玛卡巴卡玛
卡巴卡玛卡巴卡轰玛卡巴卡
玛卡巴卡轰巴卡玛巴轰伊卡
阿卡噢轰咿呀呦咿呀呦咿呀
呦轰

伊卡阿卡噢轰
```

[https://github.com/zgsfsec/makabaka/blob/main/makabaka.txt](https://github.com/zgsfsec/makabaka/blob/main/makabaka.txt)

这是解密方式

```python
decoding_rules = {
    'a': '玛卡巴卡轰',    
    'b': '阿巴雅卡轰',
    'c': '伊卡阿卡噢轰',
    'd': '哈姆达姆阿卡嗙轰',
    'e': '咿呀呦轰',
    'f': '玛卡雅卡轰',
    'g': '伊卡阿卡轰',
    'h': '咿呀巴卡轰',
    'i': '达姆阿卡嗙轰',
    'j': '玛卡巴卡玛卡巴卡轰',
    'k': '玛卡巴卡玛卡巴卡玛卡巴卡轰',
    'l': '玛卡巴卡玛卡巴卡玛卡巴卡玛卡巴卡轰',
    'm': '阿巴雅卡阿巴雅卡轰',
    'n': '阿巴雅卡阿巴雅卡阿巴雅卡轰',
    'o': '阿巴雅卡阿巴雅卡阿巴雅卡阿巴雅卡轰',
    'p': '伊卡阿卡噢伊卡阿卡噢轰',
    'q': '伊卡阿卡噢伊卡阿卡噢伊卡阿卡噢轰',
    'r': '伊卡阿卡噢伊卡阿卡噢伊卡阿卡噢伊卡阿卡噢轰',
    's': '哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰',
    't': '哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰',
    'u': '哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰',
    'v': '咿呀呦咿呀呦轰',
    'w': '咿呀呦咿呀呦咿呀呦轰',
    'x': '咿呀呦咿呀呦咿呀呦咿呀呦轰',
    'y': '咿呀呦咿呀呦咿呀呦咿呀呦咿呀呦轰',
    'z': '玛卡雅卡玛卡雅卡轰',
    'A': '玛卡雅卡玛卡雅卡玛卡雅卡轰',
    'B': '玛卡雅卡玛卡雅卡玛卡雅卡玛卡雅卡轰',
    'C': '伊卡阿卡伊卡阿卡轰',
    'D': '伊卡阿卡伊卡阿卡伊卡阿卡轰',
    'E': '伊卡阿卡伊卡阿卡伊卡阿卡伊卡阿卡轰',
    'F': '咿呀巴卡咿呀巴卡轰',
    'G': '咿呀巴卡咿呀巴卡咿呀巴卡轰',
    'H': '咿呀巴卡咿呀巴卡咿呀巴卡咿呀巴卡轰',
    'I': '咿呀巴卡咿呀巴卡咿呀巴卡咿呀巴卡咿呀巴卡轰',
    'J': '达姆阿卡嗙达姆阿卡嗙轰',
    'K': '达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙轰',
    'L': '达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙轰',
    'M': '达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙达姆阿卡嗙轰',
    'N': '巴卡巴卡轰',
    'O': '巴卡巴卡巴卡巴卡轰',
    'P': '巴卡巴卡巴卡巴卡巴卡巴卡轰',
    'Q': '巴卡巴卡巴卡巴卡巴卡巴卡巴卡巴卡轰',
    'R': '巴卡巴卡巴卡巴卡巴卡巴卡巴卡巴卡巴卡巴卡轰',
    'S': '呀呦轰',
    'T': '呀呦呀呦轰',
    'U': '呀呦呀呦呀呦轰',
    'V': '呀呦呀呦呀呦呀呦轰',
    'W': '呀呦呀呦呀呦呀呦呀呦轰',
    'X': '达姆阿卡轰',
    'Y': '达姆阿卡达姆阿卡轰',
    'Z': '达姆阿卡达姆阿卡达姆阿卡轰',
    '0': '达姆阿卡达姆阿卡达姆阿卡达姆阿卡轰',
    '1': '达姆阿卡达姆阿卡达姆阿卡达姆阿卡达姆阿卡轰',
    '2': '玛巴轰',
    '3': '玛巴玛巴轰',
    '4': '玛巴玛巴玛巴轰',
    '5': '玛巴玛巴玛巴玛巴轰',
    '6': '巴卡玛巴轰',
    '7': '巴卡玛巴巴卡玛巴轰',
    '8': '巴卡玛巴巴卡玛巴巴卡玛巴轰',
    '9': '巴卡玛巴巴卡玛巴巴卡玛巴巴卡玛巴轰',
    '=': '妈个巴子轰',
    '/': '妈个巴卡轰',
    '+': '妈个巴达轰',
    ' ': '空个巴子轰',
}
```

```python
rules = {value: key for key, value in decoding_rules.items()}

cipher = "咿呀巴卡轰哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰伊卡阿卡噢伊卡阿卡噢轰哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰妈个巴卡轰妈个巴卡轰玛卡巴卡玛卡巴卡玛卡巴卡玛卡巴卡轰玛卡巴卡玛卡巴卡轰阿巴雅卡阿巴雅卡阿巴雅卡轰玛卡巴卡玛卡巴卡玛卡巴卡玛卡巴卡轰玛卡巴卡玛卡巴卡轰阿巴雅卡阿巴雅卡阿巴雅卡轰玛卡巴卡玛卡巴卡玛卡巴卡玛卡巴卡轰玛卡巴卡轰阿巴雅卡阿巴雅卡阿巴雅卡轰玛卡雅卡玛卡雅卡轰阿巴雅卡阿巴雅卡阿巴雅卡阿巴雅卡轰哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰哈姆达姆阿卡嗙哈姆达姆阿卡嗙哈姆达姆阿卡嗙轰伊卡阿卡噢轰阿巴雅卡阿巴雅卡阿巴雅卡阿巴雅卡轰阿巴雅卡阿巴雅卡轰妈个巴卡轰达姆阿卡嗙轰阿巴雅卡阿巴雅卡阿巴雅卡轰咿呀呦轰达姆阿卡达姆阿卡轰玛巴轰玛巴玛巴玛巴轰咿呀呦轰咿呀巴卡轰咿呀呦轰巴卡玛巴巴卡玛巴巴卡玛巴巴卡玛巴轰玛卡巴卡玛卡巴卡玛卡巴卡轰玛卡巴卡玛卡巴卡轰巴卡玛巴轰伊卡阿卡噢轰咿呀呦咿呀呦咿呀呦轰伊卡阿卡噢轰"

target = ""
result = []
for c in cipher:
    target += c
    
    if target in rules:
        result.append(rules[target])
        target = ""

print(result)
print("".join(result))
```

解得：

https//ljnljnlanzoutcom/ineY24ehe9kj6cwc

得到地址

[https://ljnljn.lanzout.com/ineY24ehe9kj](https://ljnljn.lanzout.com/ineY24ehe9kj6cwc6F2A)

解压码6cwc

得到了一个新的存档文件

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/17.png" alt="" style="max-width: 80%; height: auto;">

新的旧存档里面说

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/18.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/19.png" alt="" style="max-width: 80%; height: auto;">

地图文件在\saves\treasure\data下面，有一个map_0.data，就是它

[https://mctoolbox.net/zh-cn/map-art-extractor](https://mctoolbox.net/zh-cn/map-art-extractor)

可以转化成png

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/20.png" alt="" style="max-width: 80%; height: auto;">

这很明显是歪了，将每一行比上一行左移3

```python
from PIL import Image
import numpy as np
from pathlib import Path

base = Path(__file__).resolve().parent

image = Image.open(base / "map-0.png")
pixels = np.array(image)
shifted = pixels.copy()

for y in range(pixels.shape[0]):
    shifted[y] = np.roll(pixels[y], shift=-(y * 3), axis=0)

Image.fromarray(shifted).save(base / "map-0s.png")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/21.png" alt="" style="max-width: 80%; height: auto;">

得到完整兑换码MAP-9C41

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/22.png" alt="" style="max-width: 80%; height: auto;">

### 04 小灰灰的情感故事（2）-小灰灰的合约
#### 题目
小灰灰递给你了一份合约，这是什么？


<a href="/Download/WpCTF/Comp/P26/Mi/%E5%B0%8F%E7%81%B0%E7%81%B0%E7%9A%84%E6%83%85%E6%84%9F%E6%95%85%E4%BA%8B%EF%BC%882%EF%BC%89.zip" download>
    文件
</a>

#### 答案
#### 过程


<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/23.png" alt="" style="max-width: 80%; height: auto;">

告诉我们需要找key跟secret，这俩都在链上

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/24.png" alt="" style="max-width: 80%; height: auto;">

这里告诉我们网络是Sepolia，链是11155111，合约是0xd705E7E570B7e2E96D0BC085004Bf48bF7DD49dD

```python
import requests

rpc = "https://ethereum-sepolia-rpc.publicnode.com"

for i in (0, 1):
    payload = {
        "jsonrpc": "2.0",
        "method": "eth_getStorageAt",
        "params": [
            "0xd705E7E570B7e2E96D0BC085004Bf48bF7DD49dD",
            f"0x{i}",
            "latest"
        ],
        "id": 1
    }

    response = requests.post(rpc, json=payload, timeout=30)
    response.raise_for_status()
    print(response.json())
```

请求一下

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/25.png" alt="" style="max-width: 80%; height: auto;">

```python
key = 0x8d2424271f65784000023e9e281556775436321cea7300779841a29d64bad75a
secret = 0xdd677061641d10285f714aae5a7431120b580268b5003314ea24d6e064bad75a

res = key ^ secret

print(res.to_bytes((res.bit_length() + 7) // 8, "big"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/26.png" alt="" style="max-width: 80%; height: auto;">

### 05 狐狸留下的痕迹3
#### 题目（动态）
第二周的题目来啦，想必大家对该次攻击流程已经有了初步的理解。

#### 答案
flag{a1716bd2-41c2-45af-9595-463a0734de57}

#### 过程
从“免费领取”的网页出发，追踪浏览器、协议处理程序和皮肤预览页。

##### 剧情 入口回溯
“我就点了一下免费。”佛克斯刀哥反复强调。你从 Edge 的访问记录入手，对照抓包中的页面请求，追查输入法如何打开预览页，以及页面里的异常代码。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### C1 在 Edge 历史中找到“免费领取输入法皮肤”首页的访问记录，页面标题是什么？（按原文，含标点和空格）
\Users\FOXDOG\AppData\Local\Microsoft\Edge\User Data\Default\History这个位置

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/27.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/28.png" alt="" style="max-width: 80%; height: auto;">

可以看到是个数据库文件

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/29.png" alt="" style="max-width: 80%; height: auto;">

荒野赤狐 · 免费领取输入法皮肤

##### C2 读取 C1 对应的 Edge History 中 urls.last_visit_time。换算为 UTC+8，截去小数秒，不四舍五入，提交最后访问时间。只用镜像中的浏览记录，不用抓包时间代替。
见上，时间戳13436689554551793，从1601年开始的微秒

```python
from datetime import datetime, timedelta, timezone
import time

dt = datetime(1601, 1, 1, tzinfo=timezone.utc).timestamp()
ts = dt + 13436689554551793 // 1000000

timeArray = time.localtime(ts)

timeStr = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)

print("时间戳转字符串：", timeStr)
```

2026-10-17 13:45:54

##### C3 从抓包导出首页 HTML，那个"免费领取皮肤"按钮打开的链接，用的是哪个自定义 URL 协议？（只写冒号前的协议名）
过滤器http.request.method == "GET" && tcp.dstport == 8765

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/30.png" alt="" style="max-width: 80%; height: auto;">

对第一条追踪HTTP流

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/31.png" alt="" style="max-width: 80%; height: auto;">

虽然没写免费，但是这是唯一一个按钮

href写在下面

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/32.png" alt="" style="max-width: 80%; height: auto;">

能看出来自定义协议是

sgbiz

##### C4 Windows 收到这个协议后，会照注册表里的命令启动一个程序。查 shell → open → command，接收链接的 exe 文件名是什么？
看文件\Windows\System32\config\SOFTWARE

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/33.png" alt="" style="max-width: 80%; height: auto;">

biz_helper.exe

##### C5 在抓包中找出输入法内置浏览器请求的皮肤预览 HTML，提交 URL 路径。只保留从第一个斜杠开始的部分，不含协议、主机、端口和查询参数。
见C3，给了url地址

/assets/skins/wildfox/preview.html

##### C6 看 C5 这条请求的 User-Agent，Chrome/ 后面那串四段数字的版本号是什么？（主.次.构建.补丁）
而恰好我们在搜C3的时候也见过这个地址（见C3

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/34.png" alt="" style="max-width: 80%; height: auto;">

80.0.3987.163

##### C7 静态阅读 C5 的 HTML：代码故意触发异常，并将捕获的值用于后续 Map 操作。触发该异常时调用了哪个 JavaScript 内置方法？提交“对象.方法”。无需运行网页或复现漏洞。
###### 提示 1 · 不扣分
从 try/catch 的数据流入手：追踪 catch 得到的值随后传给了哪个函数。

###### 提示 2 · 不扣分
查看 trigger() 中的内置方法调用，再核对返回值与 makeMapOdd() 的关系；不要把后续 Map 方法当成异常触发点。

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/35.png" alt="" style="max-width: 80%; height: auto;">

try catch在这里

返回hole

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/36.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/37.png" alt="" style="max-width: 80%; height: auto;">

在此处触发

JSON.stringify

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/38.png" alt="" style="max-width: 80%; height: auto;">

### 06 狐狸留下的痕迹4
#### 题目 
附件还是熟悉的那个

#### 答案
flag{89c10001-c388-4fb0-9178-eac8fedad00e}

#### 过程
文件名看起来很普通。把下载对象、落地文件和执行痕迹逐一对应起来。

##### 剧情 下载与执行
控制命令把几个看似普通的文件带进了临时目录。你需要还原下载内容，与磁盘文件核对，再查清命令调用了什么系统程序、留下了哪些执行痕迹。

本题可独立作答。填齐本套后提交，未通过时会标出具体错题。答对后领取 FLAG，回到比赛平台提交。六套题共用同一份镜像和抓包。

##### D1 受害账户的 PowerShell 历史里，有一段通过 HTTP 下载程序并保存到用户临时目录的命令。这个程序在服务器上的文件名是什么？
路径\Users\FOXDOG\AppData\Roaming\Microsoft\Windows\PowerShell\PSReadLine

1、2、3、4都是这个文件

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/39.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/40.png" alt="" style="max-width: 80%; height: auto;">

7zw.exe

##### D2 同一条命令用 -OutFile 把它存进了用户临时目录。落地后的本地文件名是什么？
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/41.png" alt="" style="max-width: 80%; height: auto;">

7z.exe

##### D3 命令里还把一条注册表路径赋给了 $k。完整路径是什么？（保留 HKCU: 前缀）
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/42.png" alt="" style="max-width: 80%; height: auto;">

HKCU:\Software\Classes\ms-settings\shell\open\command

##### D4 D3 注册表项被改写后，命令用 Start-Process 调用了哪个 Windows 自带程序，以触发这条提权链？提交文件名。本题识别命令中的调用目标，不单凭该命令断言提权成功。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/43.png" alt="" style="max-width: 80%; height: auto;">

computerdefaults.exe

##### D5 从镜像提取 D2 落地程序，同时从抓包还原对应 HTTP 响应正文。确认两者字节一致后，提交这个文件的 SHA-256。对文件原始字节计算，不包含 HTTP 头。
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/44.png" alt="" style="max-width: 80%; height: auto;">

就这俩

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/45.png" alt="" style="max-width: 80%; height: auto;">

http里是这俩

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/46.png" alt="" style="max-width: 80%; height: auto;">

b62ef183a03a94050cb0be5e9cc42b2d1438a4db3ac9c9a4d51ed4f25bd6726e

##### D6 按 D5 的方法，核对同目录、同名但扩展名为 .dll 的文件与对应 HTTP 下载对象。两份数据一致时，它们共同的 SHA-256 是多少？
见上

4c2ec53a4c1b8d1d034896ae29bd4bdc8035667e883221d693f9990d6053639a

##### D7 文件名会骗人，但 Prefetch 还能提供执行痕迹。到 Windows 的 Prefetch 目录找 D2 程序对应的 .pf 文件，完整文件名是什么？请勿运行镜像中的程序。
位于\Windows\Prefetch

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/47.png" alt="" style="max-width: 80%; height: auto;">

7Z.EXE-F9963B56.pf

##### 答案
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W2/Mi/48.png" alt="" style="max-width: 80%; height: auto;">

### 07 猜flag
#### 题目
猜flag~

#### 答案
PCTF{114514}

#### 过程
我真的猜不出来（）

