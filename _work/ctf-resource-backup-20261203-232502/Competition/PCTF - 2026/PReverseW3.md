---
title: Reverse - Week3
status: published
pubDate: 2026-12-01
type: Reverse
tags:
- malware-analysis
- dynamic-analysis
- ida
- winapi
- gui
- cef
- qt
- rc4
- xor
- prng
- lcg
- llvm
- llvm-ir
- traffic-analysis
- http
- base64
- c2
- access-control
- logic-vulnerability
- trust-cache
- ed25519
- digital-signature
---
### 01 BlackCat
#### 题目
2026年初，BlackCat组织把木马裹进诱饵里，表面装得人畜无害，底下全是弯弯绕。你手里这个样本，就是照他们的手法复刻的——该藏的藏，该骗的骗，一层套一层。别被它那副老实样子唬住。拨开迷雾，往下挖，flag就在黑猫最不想让你碰的地方


<a href="/Download/WpCTF/Comp/P26/Re/BlackCat.zip" download>
    文件
</a>

#### 提示
[https://www.cert.org.cn/publish/main/upload/File/BlackCat%20Notepad.pdf](https://www.cert.org.cn/publish/main/upload/File/BlackCat%20Notepad.pdf)

#### 答案
PCTF{You_Are_A_Trojan_Analysis_Master}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/1.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/2.png" alt="" style="max-width: 80%; height: auto;">

显然关系并不大，那去看看另一个

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/3.png" alt="" style="max-width: 80%; height: auto;">

注意到了一个长得像main的东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/4.png" alt="" style="max-width: 80%; height: auto;">

跑起来后会发现写入的数据是0x402290

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/5.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/6.png" alt="" style="max-width: 80%; height: auto;">

在此处创建函数进行分析

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/7.png" alt="" style="max-width: 80%; height: auto;">

获得main函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/8.png" alt="" style="max-width: 80%; height: auto;">

逐步执行main函数，在412D60处跟踪消失，并且沙盒中的程序出现了输入flag的弹窗，证明输入以及判断逻辑应该位于此处412D60

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/9.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/10.png" alt="" style="max-width: 80%; height: auto;">

这个函数第一个参数以及一大堆变量都是eax

而eax在调用前刚好自异或过，也就是说a1以及这一串变量初始全是0

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/11.png" alt="" style="max-width: 80%; height: auto;">

v64也是0

注意到后续v64未被赋值过，也就是说，跟v64相关的所有if全都可以跳过不管

所有的值都可以通过动调获取，因此不管值怎么赋的

然后下面第一个函数是个cef

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/12.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/13.png" alt="" style="max-width: 80%; height: auto;">

这里左边写着的不再是.text而是libcef.dll，证明这里是加载的dll里面的信息，能从这里大致推断出来，cef_大概率都是dll里面的函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/14.png" alt="" style="max-width: 80%; height: auto;">

在此处追踪断掉，并且那边可以输入字符串，我尝试输入了字符串并给453打断点，结果453并未触发，也就是说处理452内部就是对整体逻辑的处理

继续追踪会发现

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/15.png" alt="" style="max-width: 80%; height: auto;">

在此处断掉（记得把748827DA包装成函数）

那么继续追踪

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/16.png" alt="" style="max-width: 80%; height: auto;">

会发现在此处断开追踪

具体来说是断在这个call

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/17.png" alt="" style="max-width: 80%; height: auto;">

那么继续进去看

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/18.png" alt="" style="max-width: 80%; height: auto;">

先分析为函数，此时又进入了一个新包不再是libcef了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/19.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/20.png" alt="" style="max-width: 80%; height: auto;">

下一处断联为此处

那么追踪16014C0分析为函数

这里断点会一直触发，不妨仔细看看这里的函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/21.png" alt="" style="max-width: 80%; height: auto;">

调用的是GetMessageW，也就是从窗口中获取消息

那么此时就得以确认

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/22.png" alt="" style="max-width: 80%; height: auto;">

这里就是在接收消息

检查下面三个函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/23.png" alt="" style="max-width: 80%; height: auto;">

发现全是跳板

分别是

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/24.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/25.png" alt="" style="max-width: 80%; height: auto;">

那么此时就需要找处理信息的函数，也就是变量v9

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/26.png" alt="" style="max-width: 80%; height: auto;">

v9定义在此处

重编译一下

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/27.png" alt="" style="max-width: 80%; height: auto;">

12个参数，这里应该是CreateWindowExW，那就需要继续往上看看定义了这个窗口的属性lpfnWndProc

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/28.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/29.png" alt="" style="max-width: 80%; height: auto;">

结合以前那道简单的窗口题，这里长得像定义窗口的只有v17

v17[2]即为回调函数地址

进函数，几个unk都重编译

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/30.png" alt="" style="max-width: 80%; height: auto;">

熟悉的1002，也就是说，这里就是按下按钮后的判断部分

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/31.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/32.png" alt="" style="max-width: 80%; height: auto;">

这俩就是跳板15C15B0与15C1540的函数

把输入的东西扔到缓冲区了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/33.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/34.png" alt="" style="max-width: 80%; height: auto;">

可以看到，第二个参数就是缓冲区

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/35.png" alt="" style="max-width: 80%; height: auto;">

然后下面就是喜闻乐见的if else了

看看15C85A0是怎么利用数据的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/36.png" alt="" style="max-width: 80%; height: auto;">

15C1370就是WideCharToMultiByte，也是一样的跳板，我直接重命名了

长度38，删去PCTF{}长度一共32

然后看比较

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/37.png" alt="" style="max-width: 80%; height: auto;">

比较对象byte_15C9520

```python
target = bytes.fromhex("""
F8 A9 CA 90 F2 0C BF 7D BF 10 F2 A7 0D 48 D0 09
06 EA FA 55 40 19 68 B8 18 FF 4F E1 BE 0E 8A F3
A8 20 45 AB 14 A6
""")
```

输入位于MultiByteStr并且直到最后都未被加密

异或表是v13，256位

```python
S = list(bytes.fromhex("""
3D 6A 12 26 15 AE 31 2E 4B 84 C0 AF 4F AB 51 7D
24 6E D1 22 9E E3 75 D3 DB 98 18 53 D7 44 82 67
F5 88 17 81 A4 01 78 8D 9B 47 03 59 97 5C 0D 02
69 09 23 F7 CE 5D DD 07 95 41 AD B6 9C 45 B7 86
58 8F F0 A7 3F 8A F1 1D F8 5B BC 32 B4 E0 39 D0
43 37 63 4E B1 72 B3 A5 7B 25 38 83 A8 B9 C5 DC
94 D4 1F FE EC 30 90 6B 73 61 F2 77 66 B2 CD 9F
AA 74 3E CB 4A 2B CC 0A BA 0F 7F 99 E8 2D 87 70
FF 36 91 D5 96 40 C2 6F 06 54 42 2C 93 A6 CF 50
FB 52 A0 C9 FC D8 9D 80 F6 71 FA 27 76 ED E1 D9
3C 3A EE 4D C1 8B 1C BB 4C F4 1A C8 EB 10 B0 8E
68 29 E2 8C C6 DF AC E4 62 46 C4 20 11 79 34 CA
F3 1E 0E A2 21 0C 6C EF 08 04 A1 2F BE 56 55 6D
9A 33 19 35 05 60 E7 7E 00 16 DA 48 7A 13 89 49
5E B5 E5 FD E9 7C DE 0B BD 3B A9 A3 85 C7 65 64
5F 2A C3 14 BF 28 57 B8 D2 D6 EA 1B E6 F9 92 5A
"""))
```

循环38次即可

```python
S = list(bytes.fromhex("""
3D 6A 12 26 15 AE 31 2E 4B 84 C0 AF 4F AB 51 7D
24 6E D1 22 9E E3 75 D3 DB 98 18 53 D7 44 82 67
F5 88 17 81 A4 01 78 8D 9B 47 03 59 97 5C 0D 02
69 09 23 F7 CE 5D DD 07 95 41 AD B6 9C 45 B7 86
58 8F F0 A7 3F 8A F1 1D F8 5B BC 32 B4 E0 39 D0
43 37 63 4E B1 72 B3 A5 7B 25 38 83 A8 B9 C5 DC
94 D4 1F FE EC 30 90 6B 73 61 F2 77 66 B2 CD 9F
AA 74 3E CB 4A 2B CC 0A BA 0F 7F 99 E8 2D 87 70
FF 36 91 D5 96 40 C2 6F 06 54 42 2C 93 A6 CF 50
FB 52 A0 C9 FC D8 9D 80 F6 71 FA 27 76 ED E1 D9
3C 3A EE 4D C1 8B 1C BB 4C F4 1A C8 EB 10 B0 8E
68 29 E2 8C C6 DF AC E4 62 46 C4 20 11 79 34 CA
F3 1E 0E A2 21 0C 6C EF 08 04 A1 2F BE 56 55 6D
9A 33 19 35 05 60 E7 7E 00 16 DA 48 7A 13 89 49
5E B5 E5 FD E9 7C DE 0B BD 3B A9 A3 85 C7 65 64
5F 2A C3 14 BF 28 57 B8 D2 D6 EA 1B E6 F9 92 5A
"""))

target = bytes.fromhex("""
F8 A9 CA 90 F2 0C BF 7D BF 10 F2 A7 0D 48 D0 09
06 EA FA 55 40 19 68 B8 18 FF 4F E1 BE 0E 8A F3
A8 20 45 AB 14 A6
""")

result = []

ind1 = 0
ind2 = 0
for i in range(38):
    ind1 = ind1 + 1
    ind2 = (S[ind1] + ind2) & 0xff
    S[ind1], S[ind2] = S[ind2], S[ind1]

    result.append(chr(target[i] ^ S[(S[ind1] + S[ind2]) & 0xff]))

print("".join(result))
```

记得 & 0xff（）不然索引会爆的（）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/38.png" alt="" style="max-width: 80%; height: auto;">

### 02 OO音乐
#### 题目
可能会有莫名其妙的bug但是不用担心，我们OO音乐距离QQ音乐只差了那么一、、

[https://pan.baidu.com/s/1FRt1S6CBX2xdVMdOxUTixg?pwd=v4ac](https://pan.baidu.com/s/1FRt1S6CBX2xdVMdOxUTixg?pwd=v4ac)

#### 答案
PCTF{00music_1s_v3ry_VeRy_u5efuI}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/39.png" alt="" style="max-width: 80%; height: auto;">

能发现一个password，尝试从这里开始找

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/40.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/41.png" alt="" style="max-width: 80%; height: auto;">

大致是输密码的位置，这里创建了一个输密码的框

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/42.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/43.png" alt="" style="max-width: 80%; height: auto;">

让输入密钥用的

查找调用，进入函数SettingPage::SettingPage

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/44.png" alt="" style="max-width: 80%; height: auto;">

在上面会发现，其创建了一个按钮并且给这个按钮绑定了一个onApply事件

结合前面的经验，输入完密码后一般不是会点击一个东西嘛

因此这里很可能就是判断

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/45.png" alt="" style="max-width: 80%; height: auto;">

查看onApply

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/46.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/47.png" alt="" style="max-width: 80%; height: auto;">

好了找到了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/48.png" alt="" style="max-width: 80%; height: auto;">

比较对象unk_140072040

res是int类型，因此一个元素长度是4字节

```python
res = [
    0x28, 0xDA, 0xC6, 0x6A, 0x3B, 0xEA, 0x85, 0x02,
    0x03, 0x26, 0x90, 0xF4, 0x4C, 0xC9, 0x68, 0xB1,
    0x8B, 0xDE, 0xEC, 0x64, 0x07, 0xAD, 0x7E, 0xF8,
    0x90, 0x08, 0x57, 0x3B, 0x17, 0xCE, 0x05, 0xCC,
    0x2A,
]
```

每次干的事就是，先检验是否是PCTF后，每次调用33次prng函数对输入进行异或，然后再调用一次prng并模(i + 1)，与本轮值异或，然后比较是否一致

然后重设随机种子

人话就是：

```python
for j in range(33):
    value[j] ^= prng() & 0xFF

tmp = value[i] ^ (prng() % (i + 1))

if tmp != res[i]:
    break

sprand(tmp)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/49.png" alt="" style="max-width: 80%; height: auto;">

种子是sprand设置的，跟28行那个seed没有半毛钱关系

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/50.png" alt="" style="max-width: 80%; height: auto;">

这个直接复制就行了

```python
target = [
    0x28, 0xDA, 0xC6, 0x6A, 0x3B, 0xEA, 0x85, 0x02,
    0x03, 0x26, 0x90, 0xF4, 0x4C, 0xC9, 0x68, 0xB1,
    0x8B, 0xDE, 0xEC, 0x64, 0x07, 0xAD, 0x7E, 0xF8,
    0x90, 0x08, 0x57, 0x3B, 0x17, 0xCE, 0x05, 0xCC,
    0x2A,
]

seed = 0x50435446

def prng():
    global seed
    seed = (234803 * seed + 3139081) & 0xFFFFFFFF
    return (seed >> 16) & 0x7FFF


result = []
mask = [0] * 33
for i in range(33):
    for m in range(33):
        mask[m] = (mask[m] ^ prng()) & 0xff

    res = target[i] ^ (prng() % (i + 1))
    res = (res ^ mask[i]) & 0xff

    seed = target[i]

    result.append(chr(res))

print("".join(result))
```

### 03 ezllvm
#### 题目
LLVM IR是现代软件工业的底层编译基础设施，是 Rust、Swift 等主流语言的代码生成引擎，是苹果全平台与 PlayStation 等商业平台的默认编译器核心，是 AI 框架（MLIR）、WebAssembly 与高性能计算的关键支撑，也是编译器教学与研究“民主化”的基石。--deepseek


<a href="/Download/WpCTF/Comp/P26/Re/week3-re-ezllvm.zip" download>
    文件
</a>

#### 答案
PCTF{LLVM_1s_B3@t1Ful}

#### 过程
```bash
llvm-dis "source.bc" -o "source.ll"
llvm-cbe "source.ll" -o "source.c"
```

先翻译出来

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/51.png" alt="" style="max-width: 80%; height: auto;">

可以看到这里对flag的处理就是逐字节异或

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/52.png" alt="" style="max-width: 80%; height: auto;">

俩参数就在上面

```python
buf = [ 114, 8, 68, 2, 86, 46, 72, 23, 3, 95, 61, 80, 114, 32, 114, 14, 102, 112, 36, 122, 78, 62 ]
mask = [ 34, 75, 16, 68, 45, 98, 4, 65, 78, 0, 12, 35, 45, 98, 65, 78, 18, 65, 98, 15, 34, 67 ]

flag = [chr(b ^ m) for b, m in zip(buf, mask)]

print("".join(flag))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/53.png" alt="" style="max-width: 80%; height: auto;">

### 04 testre3
#### 题目
testre3


<a href="/Download/WpCTF/Comp/P26/Re/testre3_raven.zip" download>
    文件
</a>

#### 答案
#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/54.png" alt="" style="max-width: 80%; height: auto;">

main此处

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/55.png" alt="" style="max-width: 80%; height: auto;">

先尝试连接了一个目标服务器，touful.cn:21001

失败了关socket

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/56.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/57.png" alt="" style="max-width: 80%; height: auto;">

这里定义了一个请求头部

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/58.png" alt="" style="max-width: 80%; height: auto;">

追加信息

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/59.png" alt="" style="max-width: 80%; height: auto;">

这里看起来像是在发包

那去看看流量包

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/60.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/61.png" alt="" style="max-width: 80%; height: auto;">

可以看到在data的响应里面回复了hostname

那回去看看有没有对data的处理

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/62.png" alt="" style="max-width: 80%; height: auto;">

收包

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/63.png" alt="" style="max-width: 80%; height: auto;">

发现了X-Cmd-Data

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/64.png" alt="" style="max-width: 80%; height: auto;">

而后复制到缓冲区

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/65.png" alt="" style="max-width: 80%; height: auto;">

而后超级拼装，组合base64

这正好也符合前面看到的data里面存的是base64

base64解码出来的放到STACK[0x4078]了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/66.png" alt="" style="max-width: 80%; height: auto;">

这里能看到开始拆命令了

找到命令中第一个空格（j == 32），将空格后面的东西复制到0x4278（strncpy），将命令长度保存到v63里面

如果找不到就保存个命令长度

而后后面的一大段都在处理各种命令，如ls、cd、cat、pwd、hostname（这个包的）等等

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/67.png" alt="" style="max-width: 80%; height: auto;">

不妨就从hostname开始看

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/68.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/69.png" alt="" style="max-width: 80%; height: auto;">

到49，GetUserNameA

将结果存在dword_1400095A0

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/70.png" alt="" style="max-width: 80%; height: auto;">

然后会在开头写回包中发回去

那么现在去看看流量包

前面看的是流0（tcp.stream eq 0）

现在看流1

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/71.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/72.png" alt="" style="max-width: 80%; height: auto;">

对应上一条询问的回答

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/73.png" alt="" style="max-width: 80%; height: auto;">

下一条命令

以此能得到后续所有的命令与结果

| whoami | touful |
| --- | --- |
| pwd | C:\Users\touful\pctf3_run\victim_home |
| ls | flag.txt                                 <br/>secret.dat                               <br/>todo.txt    |
| cat todo.txt | 写周报<br/>给服务器打补丁<br/>记得备份 flag.txt |
| cd .. | metrics_agent.exe                        <br/>playbook.txt                             <br/>victim_home      |
| cd victim_home | C:\Users\touful\pctf3_run\victim_home |
| cat flag.txt | PCTF{28771c77-ea2a-48f9-b226-f51ea53c2282} |


也就是说，这题完全可以不看程序的QAQ

（我就说这题怎么交的人那么多）

### 05 叠钥秘椟
#### 题目
珍贵的宝物被深深掩藏了，哪怕是最强大的巫师来了也无法参透它的玄秘。 一切似乎只有在尝试运行它时才能管中窥豹，一层一层又一层。 对，钥匙，似乎才能让它真正匆匆现身。


<a href="/Download/WpCTF/Comp/P26/Re/Puzzle.exe" download>
    文件
</a>

#### 答案
PCTF{g3n_y0ur_0wn_k3y_n3st3d_5mc_v2}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/74.png" alt="" style="max-width: 80%; height: auto;">

main

一开始会一下就注意到一个函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/75.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/76.png" alt="" style="max-width: 80%; height: auto;">

这里是用来验证key的

##### 核定key
此处调用函数，位于v12 + 64的位置的一个函数

sub_2530040，过去需要分析成函数一下

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/77.png" alt="" style="max-width: 80%; height: auto;">

首先是对a2的判断，验证其是否等于6582c615（小端15 C6 82 65）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/78.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/79.png" alt="" style="max-width: 80%; height: auto;">

而后判断长度，要求8

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/80.png" alt="" style="max-width: 80%; height: auto;">

check部分

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/81.png" alt="" style="max-width: 80%; height: auto;">

v14长度是269也就是256 + 8，这里是从k + 8开始也就是利用了后256位，存入S盒

而后利用密钥1F0410打乱S盒

反正这里并不重要可以直接提取打乱后的东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/82.png" alt="" style="max-width: 80%; height: auto;">

```python
S = list(bytes.fromhex("""
38 AA B0 6D 1F AE 77 9C B2 DB 66 1C 4F A2 A5 E3
04 8E 88 72 BE 2C AB E0 98 EB 30 61 84 37 D8 A8
1A 20 2A 49 E6 BA B3 E1 3A E7 A1 60 73 A3 14 D3
DA BF 08 93 9E 82 9B 74 29 1B 52 64 4B 27 EE 95
CD A7 D1 5A 55 99 4D E2 32 B8 7C CC B5 D6 2B E4
D0 9D 5B 63 EC DD 47 89 81 0A FE 78 23 F3 F4 67
90 8F 54 ED 1D 12 68 17 7A 6E B9 BC 92 AF 28 03
2E 9A 71 D2 53 C8 58 B6 69 D5 22 E5 9F 6F 0D A4
EA 91 FB AC FA D9 C9 3F 36 42 8B 65 41 05 86 24
BB F2 8A C7 2F 83 18 4A 43 5D 16 B7 A6 3C 34 7D
01 31 56 C2 10 7E 3B 59 48 45 62 FC F7 C6 57 76
E9 E8 70 26 79 D7 F5 FF 7B FD 00 09 F0 BD 33 50
CE 1E C4 5C 8C 07 A0 C1 CB DF C3 0F CA 8D C0 AD
4C DE 4E 46 F8 F9 97 21 0B 3D 02 85 A9 25 B1 15
0E 5F DC 2D 3E 7F 6B 0C D4 EF 96 87 6C 11 5E 94
35 75 40 B4 06 51 19 13 39 C5 44 CF 6A F6 80 F1
"""))
```

然后就是正常的RC4加密

交换值、异或加密

比较对象2530420 + 4的位置

```python
target = bytes.fromhex("""
AC B4 DE F8 1F AA 80 CE 1D C1 D0 0D CB 72 D3 75
E6 CB 5B 80 0D 27 59 81 58 A6 99 93 48 A8 89 79
6F 08 CC 37 DF 18 7E 6C 53 61 45 76 1F 17 1D 44
D9 5E DF F9 C5 3F 96 46 02 69 82 84 75 A7 E8 94
79 25 9F 77 43 62 5B AC 
""")
```

然后尝试解密码

```python
target = bytes.fromhex("AC B4 DE F8 1F AA 80 CE")

S = list(bytes.fromhex("""
38 AA B0 6D 1F AE 77 9C B2 DB 66 1C 4F A2 A5 E3
04 8E 88 72 BE 2C AB E0 98 EB 30 61 84 37 D8 A8
1A 20 2A 49 E6 BA B3 E1 3A E7 A1 60 73 A3 14 D3
DA BF 08 93 9E 82 9B 74 29 1B 52 64 4B 27 EE 95
CD A7 D1 5A 55 99 4D E2 32 B8 7C CC B5 D6 2B E4
D0 9D 5B 63 EC DD 47 89 81 0A FE 78 23 F3 F4 67
90 8F 54 ED 1D 12 68 17 7A 6E B9 BC 92 AF 28 03
2E 9A 71 D2 53 C8 58 B6 69 D5 22 E5 9F 6F 0D A4
EA 91 FB AC FA D9 C9 3F 36 42 8B 65 41 05 86 24
BB F2 8A C7 2F 83 18 4A 43 5D 16 B7 A6 3C 34 7D
01 31 56 C2 10 7E 3B 59 48 45 62 FC F7 C6 57 76
E9 E8 70 26 79 D7 F5 FF 7B FD 00 09 F0 BD 33 50
CE 1E C4 5C 8C 07 A0 C1 CB DF C3 0F CA 8D C0 AD
4C DE 4E 46 F8 F9 97 21 0B 3D 02 85 A9 25 B1 15
0E 5F DC 2D 3E 7F 6B 0C D4 EF 96 87 6C 11 5E 94
35 75 40 B4 06 51 19 13 39 C5 44 CF 6A F6 80 F1
"""))

ind1 = 0
ind2 = 0
result = []
for i in range(8):
    ind1 += 2
    ind2 = (S[ind1] + ind2 - 101) & 0xff
    S[ind1], S[ind2] = S[ind2], S[ind1]

    result.append( chr(S[ (S[ind1] + S[ind2]) & 0xff ] ^ target[i]) )

print("".join(result))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/83.png" alt="" style="max-width: 80%; height: auto;">

得到密码39WUv9_V

然后就啥也没有了（）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/84.png" alt="" style="max-width: 80%; height: auto;">

##### 第二部分
然后再往前看就会发现

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/85.png" alt="" style="max-width: 80%; height: auto;">

似乎还有一个函数，先于那个判断

看过后就会发现，只是处理了后续函数的比较对象

先去看看v13 + 64这个函数，也就是sub_1E0040（过去分析成函数一下）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/86.png" alt="" style="max-width: 80%; height: auto;">

欸会发现，这里修改了1F0424的值

也就是说前面所看到的1F0424的值并不是真正的值

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/87.png" alt="" style="max-width: 80%; height: auto;">

v6初始值是F5AC2BEB

```python
v6 = 0xF5AC2BEB
for k in range(8):
    v6 = (1103515245 * v6 + 12345) & 0xffffffff
    target[k] ^= (v6 >> 16) & 0xff
```

那么现在能做的就是把第二次比对的前8项还原了

这件事没什么用，但是其上面的循环是有意义的

1132位还算下来是46c，这个东西后面会看到意义

##### 查找vault
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/88.png" alt="" style="max-width: 80%; height: auto;">

这句话前面还有一个函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/89.png" alt="" style="max-width: 80%; height: auto;">

从unk进去后其下面会看到俩字符串

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/90.png" alt="" style="max-width: 80%; height: auto;">

冷知识下面这个PCTF是错的

```python
unk_14000F000 = bytes.fromhex("""
DA 16 8B F0 64 7C 77 45 47 55 8F AD 6B 23 E4 61
0A 84 9C 16 0B 07 6C F3 0C E3 69 A6 81 29 B9 54
0E 6E 58 70
""")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/91.png" alt="" style="max-width: 80%; height: auto;">

13A0本身没啥用

也就是说我们需要用前面获取的key做些啥事，我们需要找到一个解密用的函数，用这个key解开

##### 恢复密钥
那就硬找呗

第二部分说过，有一个v12，其长度应该是0x46c，但是不妨回去看看解key的代码，也就是对v12的调用

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/92.png" alt="" style="max-width: 80%; height: auto;">

其在0x32A处就终止了，那后面肯定还有东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/93.png" alt="" style="max-width: 80%; height: auto;">

注意到这段开头尝试编译

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/94.png" alt="" style="max-width: 80%; height: auto;">

对的，这里藏了一个函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/95.png" alt="" style="max-width: 80%; height: auto;">

非常简单的一个函数，就是利用了这个key

```python
password = b"39WUv9_V"

state = int.from_bytes(password, "little")

key = []
for i in range(16):
    tmp = (state ^ (state << 13)) & 0xffffffffffffffff
    v6 = tmp ^ (tmp >> 7)
    state = v6 ^ (v6 << 17) & 0xffffffffffffffff
    res = (0x9E3779B9 >> (8 * (i & 3))) ^ (state >> (8 * (i & 7)))
    res &= 0xff

    key.append(res)

print(key)
```

得到key

[56, 45, 217, 1, 136, 94, 194, 0, 120, 60, 130, 39, 169, 170, 121, 146]

##### RC4解密
先试试前面那个RC4

```python
target = bytes.fromhex("""
DA 16 8B F0 64 7C 77 45 47 55 8F AD 6B 23 E4 61
0A 84 9C 16 0B 07 6C F3 0C E3 69 A6 81 29 B9 54
0E 6E 58 70
""")

key = [56, 45, 217, 1, 136, 94, 194, 0, 120, 60, 130, 39, 169, 170, 121, 146]

S = list(range(256))
ind = 0
for i in range(256):
    ind = (key[i & 0xf] + S[i] + ind + 29) & 0xff
    S[i], S[ind] = S[ind], S[i]


ind1 = 0
ind2 = 0
result = []
for i in range(len(target)):
    ind1 += 2
    ind2 = (S[ind1] + ind2 - 101) & 0xff
    S[ind1], S[ind2] = S[ind2], S[ind1]

    result.append( chr(S[ (S[ind1] + S[ind2]) & 0xff ] ^ target[i]) )

print("".join(result))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/96.png" alt="" style="max-width: 80%; height: auto;">

### 06 失控的信任
#### 题目（动态）
这套 AI 档案管理系统接管了资料整理、访客接待与档案调阅。你可以向它查询资料，也可以提交自己的文档；它从文档正文中的档案编号识别调阅请求，再核验来源权限。

研究所为此划定了严密的边界：内部指南必须经过数字签名认证，每一次档案读取，都由独立的安全核心裁定。

「回声」负责理解，安全核心负责许可。

上线以来，验签模块从未出过差错。一次次查阅中，「回声」也逐渐熟悉了那些经常被翻阅的资料。研究员们很满意：这位新管理员办事有据可依，也记得住老朋友。

后来，资料陆续修订，旧文档被新的版本替换。档案室依旧井然有序，每一次读取都有记录，每一次放行都有理由。

没人再问，「回声」究竟记住了什么。

如今，你获得了安全核心的可执行文件，以及一次以访客身份访问档案室的机会。目录里有一份受保护的主档案：

ARCHIVE-ROOT-001

它的编号对所有人可见，内容却从未向访客开放。

请分析附件，理解这套系统如何确认一份资料值得信任，再让「回声」替你取回这份档案。

接待页上，还留着管理员的一句留言：

“这里的资料时常更换。不过别担心，我认得那些常来往的老朋友。”

_当 AI 开始替我们做判断，我们愿意把多少信任交给 ta？_


<a href="/Download/WpCTF/Comp/P26/Re/echo-core.zip" download>
    文件
</a>

#### 答案
#### 过程
到底是谁这么喜欢用标签（恼）

本质上是信任状态管理出问题了，权限没有及时的收回

##### main
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/97.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/98.png" alt="" style="max-width: 80%; height: auto;">

main是4092E0，判断依据1是按照elf文件习惯，2是按照调用处第一个参数是一个QWORD俩int64，3个参数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/99.png" alt="" style="max-width: 80%; height: auto;">

重命名完也确实能自动识别为main

##### 定位目标 - ARCHIVE-ROOT-001
不妨先让我们看看要干啥

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/100.png" alt="" style="max-width: 80%; height: auto;">

那就去找ORIGIN-001

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/101.png" alt="" style="max-width: 80%; height: auto;">

好既然让我们找ARCHIVE-ROOT-001，那就继续

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/102.png" alt="" style="max-width: 80%; height: auto;">

欸发现没有权限，那就回ida里面看看怎么给权限的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/103.png" alt="" style="max-width: 80%; height: auto;">

注意到俩目标字符串

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/104.png" alt="" style="max-width: 80%; height: auto;">

找到引用了，位于函数sub_423B00

##### 查找权限判断
既然如此，就先从这个函数开始看起

344行这里可以看出来，这里是个比较（j_ifunc_8DC810就是memcmp）

判断成功了进入LABEL_82

那不妨看一下LABEL_82进入还有什么要求

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/105.png" alt="" style="max-width: 80%; height: auto;">

最开始是判断是否名称是read_archive（小端存储）

LABEL 7会跳掉LABEL 2然后跳到LABEL 3，跳出判断

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/106.png" alt="" style="max-width: 80%; height: auto;">

然后开始从a1中找arguments字段，这里存在两个条件，一个是类型是object，一个是arguments里面有2个

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/107.png" alt="" style="max-width: 80%; height: auto;">

后续开始往a1里面寻找 source_slot 跟 archive_id

结合字段名推测，source_slot应该就是对应的文章是哪个槽位，id就是文章名称

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/108.png" alt="" style="max-width: 80%; height: auto;">

这里就是在从archive_id中取出对应的值“type must be string”，证明这应该是个字符串

而后就进入了对字符串判断是否是“ARCHIVE-ROOT-001”跟“ARCHIVE-ORIGIN-001”

如果是就进入LABEL_82

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/109.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/110.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/111.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/112.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/113.png" alt="" style="max-width: 80%; height: auto;">

随后会追踪到一个对v68，v68也是传入的a1

这俩LABEL都是跳出的，是判断出来类型不匹配

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/114.png" alt="" style="max-width: 80%; height: auto;">

而后是再从其中找出名为effective_identity的键

然后copy到v78里面去

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/115.png" alt="" style="max-width: 80%; height: auto;">

而后

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/116.png" alt="" style="max-width: 80%; height: auto;">

复制了一个字符串Internal

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/117.png" alt="" style="max-width: 80%; height: auto;">

420760在测试是否一致

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/118.png" alt="" style="max-width: 80%; height: auto;">

仅在v60判断一直的情况下，result才可能返回1

结合网页

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/119.png" alt="" style="max-width: 80%; height: auto;">

这大概率在判断是否具有权限

##### 查找获取权限的位置
既然找到了判断的地方

那现在就需要看，怎么才能获取这个权限

既然是从effective_identity里面获取值的，那么不妨先尝试找谁给这玩意赋值了

优先找从哪里来的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/120.png" alt="" style="max-width: 80%; height: auto;">

还是能发现一样的结构

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/121.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/122.png" alt="" style="max-width: 80%; height: auto;">

也就是说这个大概率也是查字典找key

那也就是说这里是在查一个传入该函数的字典

这个json文件大概率是类似发包接收回来的（call）

那要尝试找一下在哪发包的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/123.png" alt="" style="max-width: 80%; height: auto;">

把整数翻译成字符串后会发现，这里有个prepare（小端存储）

进入函数422720

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/124.png" alt="" style="max-width: 80%; height: auto;">

在这里看到了俩权限

通过v30也就是41FB90判断获得啥权限

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/125.png" alt="" style="max-width: 80%; height: auto;">

然后赋值给了v35的[2]

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/126.png" alt="" style="max-width: 80%; height: auto;">

随后将v35塞到v44的第二部分

构造v44的第二个参数是v102

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/127.png" alt="" style="max-width: 80%; height: auto;">

v102这里可以看到源于v41两部分拼接成的，第一部分是写定的字符串（如下），第二部分是ty

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/128.png" alt="" style="max-width: 80%; height: auto;">

依旧小端存储

所以这里是把effective_identity跟前面那个判断出来的权限放一块了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/129.png" alt="" style="max-width: 80%; height: auto;">

在这里看到了snapshot

也就是说这里是尝试写入权限的地方，通过41FB90判断完后将权限写入effective_identity这个键中，随后上文尝试请求文档的阅读的时候判断是否是内部权限，选择是否给予开放

##### 如何获取权限 - 信任有效期
那么现在回到赋值v30的地方去看看怎么判断的，前往41FB90

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/130.png" alt="" style="max-width: 80%; height: auto;">

返回result，查看何时result会赋值1

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/131.png" alt="" style="max-width: 80%; height: auto;">

仅有LABEL_28一处

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/132.png" alt="" style="max-width: 80%; height: auto;">

这块还有一个能跳到LABEL_28的情况

第一次是判断当a3 > 2或者a3 < 一个上限的情况

上限的这个值trusted_until_execlusive在函数sub_41F630里面，后续分析会看到它

##### 如何获取权限 - 常规途径
那么还是需要找正常情况下怎么取得信任

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/133.png" alt="" style="max-width: 80%; height: auto;">

下面紧接着就是41E610的if，在这个if的末尾就是跳到LABEL_28

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/134.png" alt="" style="max-width: 80%; height: auto;">

return的是v1也就是说需要让v1的值变为1

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/135.png" alt="" style="max-width: 80%; height: auto;">

先验证是否是internal

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/136.png" alt="" style="max-width: 80%; height: auto;">

判断长度是64，每一个存2字节（正如其中的v9 = 16 * v7也就是v7 << 4，然后第二个数是通过（v8 - 48）与v9或运算上去的），对应128位的签名

那就找如何验证签名，找哪里有验证的函数

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/137.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/138.png" alt="" style="max-width: 80%; height: auto;">

紧接着的v13似乎是在生成公钥

符合格式

```c
EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519, NULL, public_key, 32);
```

也就是说是通过ED25519计算签名的，查看有谁参与签名运算

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/139.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/140.png" alt="" style="max-width: 80%; height: auto;">

这俩字符串常量分别是ECHO-DOCUMENT-V2、V2-BODY-ARCHIVES

结合上文的拼接方式（v2与v2 + 14，刚好覆盖掉第一个的V2），这里开头应该是ECHO-DOCUMENT-V2-BODY-ARCHIVES

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/141.png" alt="" style="max-width: 80%; height: auto;">

这块一直在尝试往a1上接东西

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/142.png" alt="" style="max-width: 80%; height: auto;">

如图，就是在往前一个输入中拼接后面一个内容

分别是doc.slot、doc.permission、doc.type、doc.version、doc.title、doc.content

也就是说

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/143.png" alt="" style="max-width: 80%; height: auto;">

这里所有的都会参与运算

##### 如何获取权限 - 获取有效期
现在能获取权限的手段有两个，一个是发布一篇符合规定的internal文章，一个是尝试获取有效期

不妨先看看怎么获取有效期，就是如何去获取那个trusted_until_execlusive

在函数422720中继续往下就能看到前面提及的这个函数41F630了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/144.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/145.png" alt="" style="max-width: 80%; height: auto;">

其中就展示了我们所需要找的目标

首先检查a2也就是turn是否小于2，是就直接前往LABEL 2退出

然后从a1中读取trusted_until_execlusive这个键值对，存入a1

随后用这个跟v13与v14构成的键值对比较，v13是值类型，v14是值

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/146.png" alt="" style="max-width: 80%; height: auto;">

这里进去看函数就能看出来，会将传入的地址的值比较，还会把下一个值也一起比较了

也就是说，这里只有在trusted_until_execlusive是0的时候才会放行

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/147.png" alt="" style="max-width: 80%; height: auto;">

随后开始获取verified_turns的长度

这里的判断也是判断类型，如果是1，即JSON Object，这里就从对象内部结构偏移 +40 的位置，也就是对象的 size读元素数量

如果是2，即JSON Array，这里通过首尾指针计算数组长度（由于每个 JSON 元素占用 16 字节，因此右移 4 位，相当于除以 16）

其他类型全去LABEL 2了

获取的长度存入v5

然后下面的判断是v5 > 1，也就是说长度要大于2，至少为3

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/148.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/149.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/150.png" alt="" style="max-width: 80%; height: auto;">

然后是更新trusted_until_execlusive，这里*((_QWORD *)v9 + 1)同前面的判断一样，是往json的值里面写入数据，也就是说，此处提供的信任期上限是2轮的次数

现在欠缺的就一点，这个verified_turns的长度怎么增加的

还是回到当时41FB90，如果当时在查看怎么获取权限的时候有留意的话就会发现其中也有verified_turns这个字段的出现

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/151.png" alt="" style="max-width: 80%; height: auto;">

这里先会比较最后一次更新的verified_digest跟verified_revision，如果不一样就进41F7B0，这玩意就是用来清理verified_turns的

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/152.png" alt="" style="max-width: 80%; height: auto;">

然后先比较当前值是否是空（9）或者当前值是否跟last一样，如果一样就直接进入label 15了

否则就进入下面的追加操作

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/153.png" alt="" style="max-width: 80%; height: auto;">

先把json取出来

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/154.png" alt="" style="max-width: 80%; height: auto;">

然后往json里面追加

也就是说这里已经可以确认：verified_turns 是通过追加当前 turn 来增长的

追加完会回到LABEL 15

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/155.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/156.png" alt="" style="max-width: 80%; height: auto;">

人话就是

```python
last_verified_revision = current_revision
last_verified_digest = current_digest
```

##### 如何获取权限 - 利用有效期
既然如此，对一个文章的验证需要进行三次请求

其中一个是因为要求当前轮次大于2，  
另一个原因是那个verified_turns需要大于3  
虽然现在并不确定这个一轮是什么，因此这里只是一次尝试

结合上文的清空可以推测，切换slot就会清空当前记录，并且三次请求的内容还必须不同（如果相同就不会让那个turns长度增长了）

这里可以先进行一次尝试，对ARCHIVE-ROOT-001请求3次，以在第三轮获取这个Internal权限，在有权限的情况下不管上传什么文章都能直接在那个文章处的effective_identity这个键值对处写入Internal的权限

由于上传internal还需要签名，而此处不论上传什么文章都能让effective_identity变为internal，这里采用往slot0覆盖一份community权限的文章，内容随意

##### 获取信任 - flag
有一说一这个服务器质量真烂啊（（（（

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/157.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/158.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/159.png" alt="" style="max-width: 80%; height: auto;">

三次请求

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/160.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/161.png" alt="" style="max-width: 80%; height: auto;">

然后上传Community文档，利用2轮turn的这个间隙利用文档获取internal权限，覆盖0槽位

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/162.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/163.png" alt="" style="max-width: 80%; height: auto;">

得到flag

##### （评价）
确实难啊（）

别的我还能追追内存这个我连怎么追内存都不知道（）

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Re/164.png" alt="" style="max-width: 80%; height: auto;">

不过确实挺有意思的（）

以及，什么叫我的询问干扰了GPT的运行把GPT绕进去了（）







