---
title: Reverse - Week4
status: published
pubDate: 2026-12-01
type: Reverse
tags:
- custom VM
- bytecode
- opcode dispatch
- instruction simulation
- 32-bit integer
- little-endian
- circular shift
- ROL
- ROR
- XOR
- arithmetic obfuscation
- state machine
- reverse operations
- Python
- flag reconstruction
---
### 01 更适合中国宝宝的VM
#### 题目
zzy大王因为贪玩狂热运输被卷入了一套交通流水线里, 请你从复杂的结点里把他拯救出来 flag格式: flag{}


<a href="/Download/WpCTF/Comp/P26/Re/mini_pipeline.zip" download>
    文件
</a>

#### 答案
flag{n0des_in_rev3rse}

#### 过程
（好简单的vm（））

main

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/1.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/2.png" alt="" style="max-width: 80%; height: auto;">

长度22，格式flag{...}

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/3.png" alt="" style="max-width: 80%; height: auto;">

这里把输入的变成32位整数了，存入v25

看vm

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/4.png" alt="" style="max-width: 80%; height: auto;">

首先进v20 == 2

把v25的第v15个数4字节循环左移表里面取出来的那么多位

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/5.png" alt="" style="max-width: 80%; height: auto;">

而后

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/6.png" alt="" style="max-width: 80%; height: auto;">

处理状态量v16跟v15跟v18

然后就循环回去了

也就是说，处理v25的也就只有最上面的一个if else

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/7.png" alt="" style="max-width: 80%; height: auto;">

一共4种可能：0、1、2、3

0：第v15位（最大值3）取表异或

1同0

2：4字节循环左移

3：4个整数里俩交换

自1540E0开始的

很短一个vm，可以直接模拟

```python
data = bytes.fromhex("""
02 02 00 37 1A 00 00 00  00 03 00 51 B9 81 26 6A
00 00 00 5B A8 A0 29 34  02 03 00 59 05 00 00 00
02 00 00 55 09 00 00 00  03 00 01 72 00 00 00 00
00 02 00 76 CB 4F 50 DF  02 01 00 66 1E 00 00 00
01 02 00 73 83 BC 82 15  01 02 00 68 C1 50 6A F8
01 01 00 90 6A 66 9D FE  00 01 00 84 5A FD F3 4D
01 00 00 96 3C C8 36 F4  03 03 01 98 00 00 00 00
03 01 02 90 00 00 00 00  02 00 00 B0 0D 00 00 00
01 01 00 AC 8A A8 ED 02  02 02 00 4B 0D 00 00 00
00 01 00 AC D9 9A 24 17  03 01 02 CB 00 00 00 00
01 03 00 CC 53 A3 3C 93  00 02 00 D4 A1 BF 14 3A
03 02 03 DA 00 00 00 00  03 03 02 DC 00 00 00 00

F1 4B 85 32 C3 F3 F7 E7  47 3D 7F 8F 1F EC D0 24
00 00 00 00 00 00 00 00  00 00 00 00 00 00 00 00
""")

e0 = 0
e1 = 1
e2 = 2
e3 = 3
e4 = 4

index = 3
inst = 3
mask = 0
immed = 3
single = 8

while True:
    v = data[e0 + 8 * immed]

    imm = int.from_bytes(data[(e4 + 8 * immed):(e4 + 8 * immed + 4)], "little")
    match (v):
        case 0:
            print(f"{index}: add 0x{imm:02X}")
        case 1:
            print(f"{index}: xor 0x{imm:02X}")
        case 2:
            print(f"{index}: ROL4 0x{imm:02X}")
        case 3:
            print(f"{index} - {data[e2 + 8 * immed]}: switch")
        case _:
            print("sth wrong......")
            break

    mask |= single

    inst = data[e3 + 8 * immed] ^ (7 * inst + 61)
    if (inst == 0xFF):
        print(f"over 0x{mask:02X}")
        break
    if (inst <= 0x17):
        immed = inst
        single = 1 << inst

        if ((mask & single) == 0):
            index = data[e1 + 8 * inst]

            if (index < 4):
                continue

    print("sth wrong......")
    break
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/8.png" alt="" style="max-width: 80%; height: auto;">

那逆操作就行了

比较对象

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/9.png" alt="" style="max-width: 80%; height: auto;">

```python
from arutiko.ImmiC import ror32

cipher = [0x32854BF1, 0xE7F7F3C3, 0x8F7F3D47, 0x24D0EC1F]
MASK = 0xFFFFFFFF

cipher[2] = ror32(cipher[2], 0x0D)
cipher[2] = (cipher[2] - 0xDF504FCB) & MASK
cipher[2] = (cipher[2] ^ 0x1582BC83) & MASK
cipher[1] = ror32(cipher[1], 0x1E)

cipher[0] = (cipher[0] ^ 0xF436C83C) & MASK
cipher[0] = ror32(cipher[0], 0x09)
cipher[2] = (cipher[2] - 0x3A14BFA1) & MASK
cipher[3] = (cipher[3] - 0x6A2681B9) & MASK

cipher[1] = (cipher[1] ^ 0x2EDA88A) & MASK
cipher[0] = (cipher[0] - 0x3429A0A8) & MASK
cipher[3], cipher[2] = cipher[2], cipher[3]
cipher[1] = (cipher[1] - 0x17249AD9) & MASK

cipher[1], cipher[0] = cipher[0], cipher[1]
cipher[3] = (cipher[3] ^ 0x933CA353) & MASK
cipher[2] = (cipher[2] ^ 0xF86A50C1) & MASK
cipher[1], cipher[2] = cipher[2], cipher[1]

cipher[1] = (cipher[1] ^ 0xFE9D666A) & MASK
cipher[2] = ror32(cipher[2], 0x1A)
cipher[3], cipher[1] = cipher[1], cipher[3]
cipher[3], cipher[2] = cipher[2], cipher[3]

cipher[0] = ror32(cipher[0], 0x0D)
cipher[1], cipher[2] = cipher[2], cipher[1]
cipher[1] = (cipher[1] - 0x4DF3FD5A) & MASK
cipher[3] = ror32(cipher[3], 0x05)

result = [c.to_bytes((c.bit_length() + 7) // 8, "little") for c in cipher]
print(result)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W4/Re/10.png" alt="" style="max-width: 80%; height: auto;">

n0des_in_rev3rse

