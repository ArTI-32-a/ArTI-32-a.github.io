---
title: Crypto - Week3
status: published
pubDate: 2026-12-03
type: Crypto
tags:
- rsa
- coppersmith
- roca
- discrete-log
- bit-lifting
- continued-fractions
- crt
- ecdsa
- related-nonce
- partial-nonce-leakage
- hidden-number-problem
- lll
- paillier
- randomness-reuse
- franklin-reiter
- mt19937
- state-recovery
- md5
- length-extension-attack
- lfsr
- correlation-attack
- sagemath
---
### 01 BrokenTelemetry
#### 题目
实验室从损坏的 RSA 加速器中导出了一个素数快照和一条遥测记录。 工程师确认快照中的问号区域已经无法恢复，并且遥测值在写入日志前还经过了一次平方处理。他们认为这些残留信息不足以影响 RSA 的安全性。


<a href="/Download/WpCTF/Comp/P26/Cr/BrokenTelemetry.zip" download>
    文件
</a>

#### 答案
PCTF{sFSM3a3H9lq15RGLgvhIoesMokJXj3YR}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/1.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/2.png" alt="" style="max-width: 80%; height: auto;">

泄露了p的部分信息，仅仅只有x跟y不知道

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/3.png" alt="" style="max-width: 80%; height: auto;">

而同时，x跟y的关系也被泄露了

不妨先尝试恢复reading

$ telemetry=reading^2 \mod(modulus) $

那么逐位测试即可

```python
roots = [1]
telemetry = 196667303509063022432443993397506006406491179008143634035326114425401

for k in range(1, 228):
    bit = 1 << k
    modules = bit << 1

    nexts = []
    for r in roots:
        for cand in (r, r + bit):
            if cand * cand % modules == telemetry % modules:
                nexts.append(cand)

    roots = nexts

print(roots)
```

会得到4个结果

分别是

$ ±r $、$ ±r+2^{227} $

然后可以开始尝试解x跟y

令

$ S=(reading-bias) \mod modules $

由于

$ 7x+11y=S $

因此不妨左右两边同时模11

$ 7x \equiv S \pmod {11} $

也就是说，由于8是7在11下的模逆元

$ x_0=8S \mod 11 $

$ y_0=\left\lfloor (S - 7x) / 11 \right\rfloor $

这样就得到一组解，而由于是加法，此时x仅有1 - 10，而x有224位，很明显这样x不止一组解

因此让$ x_0 $、$ y_0 $分别 - 11k、+ 7k，都能满足这个方程

然后把得到的x跟y扔到p里面尝试分解n，如果分解n成功即视作成功

由于t很小（228位左右），低于n的三次根号（341左右），可以直接铜锁小根分解

```python
A = (high << 488) + (x0 << 264) + (middle << 248) + (y0 << 24) + low
B = (11 << 264) - (7 << 24)

p = A + B * t
```

这样就能把其转化为多项式

```python
from sage.all import ZZ, Zmod, PolynomialRing
from hashlib import sha256

readings = [1]
telemetry = 196667303509063022432443993397506006406491179008143634035326114425401
n = 86112801012046195955625118033876210298698164198282666453669837537449271330277892678342867572568669053941236048788443497329548846501196445996220526517564429405732497015486203139203228052757759379015041351245071797053943566045348906988180720688683534570186975208320095120235493476371253302004628991532704386029
e = 65537

field_bits = (24, 224, 16, 224, 24)
telemetry_bits = 228
high_bits, x_bits, middle_bits, y_bits, low_bits = field_bits
def telemetry_bias(high, middle, low):
    material = (
        high.to_bytes(high_bits // 8, "big")
        + middle.to_bytes(middle_bits // 8, "big")
        + low.to_bytes(low_bits // 8, "big")
        + b"PCTF-RSA-TELEMETRY"
    )
    mask = (1 << telemetry_bits) - 1
    return (int.from_bytes(sha256(material).digest(), "big") & mask) | 1
high   = 0xd6c973
middle = 0xde9e
low    = 0xec4351
modulus = 1 << telemetry_bits
bias = telemetry_bias(high, middle, low)

for k in range(1, 228):
    bit = 1 << k
    modules = bit << 1

    nexts = []
    for r in readings:
        for cand in (r, r + bit):
            if cand * cand % modules == telemetry % modules:
                nexts.append(cand)

    readings = nexts


for reading in readings:
    s = (reading - bias) % modulus

    for S in (s, s + modulus):
        x0 = (8 * S) % 11
        y0 = (S - 7*x0) // 11

        A = (high << 488) + (x0 << 264) + (middle << 248) + (y0 << 24) + low
        B = (11 << 264) - (7 << 24)

        R = PolynomialRing(Zmod(n), "t", implementation="NTL")
        t = R.gen()
        f = B * t + A

        for root in f.monic().small_roots(X=2**221, beta=0.49, epsilon=0.015):
            t0 = ZZ(root)
            p0 = A + B*t0
            if 1 < p0 < n and n % p0 == 0:
                print("t: ", t0)
                print("p: ", p0)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/4.png" alt="" style="max-width: 80%; height: auto;">

得到p

```python
p = 11249304092657512636263864617622235702956578399568270990849599114273932682583644009012800746794519399246356272524846012347496357458361138546240800596706129
n = 86112801012046195955625118033876210298698164198282666453669837537449271330277892678342867572568669053941236048788443497329548846501196445996220526517564429405732497015486203139203228052757759379015041351245071797053943566045348906988180720688683534570186975208320095120235493476371253302004628991532704386029
e = 65537
c = 67100029860173540411630616059225557043763715743082659221197292470411250933491722793601066765240204047209486364128642521986252219157616882386667254596026201139232091123333663165719015683632761000524445867048992684213334316161897707436549869671999681277724211295839046502020834372558471902870311875311338976282
q = n // p

phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)

print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/5.png" alt="" style="max-width: 80%; height: auto;">

### 02 ROCA
#### 题目 
RSA？O！RSA！


<a href="/Download/WpCTF/Comp/P26/Cr/ROCA.zip" download>
    文件
</a>

#### 答案
PCTF{r0ca_aff1ne_state_reuse}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/6.png" alt="" style="max-width: 80%; height: auto;">

如图，问题有几个

其一，这4个素数生成方式有问题，这样生成出来的素数全都跟M同余，而M又是一个确定的数

其二，第二组素数直接复用ab了，也就是说能直接构造出来关于a、b的俩方程，那就能直接解了

$ n_0 \equiv e^a \cdot e^b \equiv e^{a+b} \mod M $

$ n_1 \equiv e^{3a} \cdot e^{5b} \equiv e^{3a+5b} \mod M $

把$ n_0 $立方，再用$ n_1 $除以$ n_0 $，就能得到

$ \frac{n_1}{n_0^{3}} \equiv e^{2b} \mod M $

启用sagemath

```python
from sage.all import Mod, discrete_log
from sympy import prime

e = 0x10001
n0 = 3778975825807276739112533469366557580233052467091957274714560359825197380779746957411568922793312474312453985522188637289233379807167174579387778475530109
n1 = 4107033648315705719951770332359448408475437115278474617060483852093234805114626931109824714513060489953529496264732482012017611938106882228798138891872469

PROFILE = 39
def primorial(num):
    result = 1
    for i in range(1, num + 1):
        result *= int(prime(i))
    return result
M = primorial(PROFILE)

r = n1 * pow(n0, -3, M) % M


base = Mod(e**2, M)
target = Mod(r, M)

period = base.multiplicative_order()
b0 = discrete_log(target, base, ord=period)

print(f"b0 = {b0}")
print(f"period = {period}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/7.png" alt="" style="max-width: 80%; height: auto;">

这样就能得到b在模M的情况下最小的正整数

随后找b，题目说了b是61位的

```python
b0 = 602359692831236638
period = 1227053193545579400

while True:
    b0 += period

    if b0 >= (1 << 61):
        break

    if b0 >= (1 << 60):
        print(f"b = {b0}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/8.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/9.png" alt="" style="max-width: 80%; height: auto;">

随后通过 

$ n \equiv k \cdot M+residue $

求小根k（这玩意是真小吧（）），residue就直接通过b构造就行了

```python
from sage.all import ZZ, Zmod, PolynomialRing
from sympy import prime

n = 3778975825807276739112533469366557580233052467091957274714560359825197380779746957411568922793312474312453985522188637289233379807167174579387778475530109
b = 1829412886376816038
e = 65537

def primorial(num):
    result = 1
    for i in range(1, num + 1):
        result *= int(prime(i))
    return result
M = primorial(39)

residue = pow(e, b, M)

R = PolynomialRing(Zmod(n), "k", implementation = "NTL")
k = R.gen()
f = M * k + residue

for root in f.monic().small_roots(X = 1 << 36, beta = 0.49):
    k0 = int(root)

    if (n % (M * k0 + residue) == 0):
        print(f"k0 = {k0}")
        print(f"p = {M * k0 + residue}")
```

得到p0

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/10.png" alt="" style="max-width: 80%; height: auto;">

```python
p = 63789061023351320217620969267028117337348423533032719368851665032557481609109
n = 3778975825807276739112533469366557580233052467091957274714560359825197380779746957411568922793312474312453985522188637289233379807167174579387778475530109
c = 607717101313922250833490895261811155171092900785914392091883815632297022698105246090620596640422618753694371588800307240794952473860636075066940347596025
e = 65537
q0 = n // p

phi = (p - 1) * (q0 - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)

print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/11.png" alt="" style="max-width: 80%; height: auto;">

### 03 badsigner
#### 题目
什么坏习惯


<a href="/Download/WpCTF/Comp/P26/Cr/%E7%AD%BE%E5%90%8D%E6%9C%BA%E7%9A%84%E5%9D%8F%E4%B9%A0%E6%83%AF.zip" download>
    文件
</a>

#### 答案
PCTF{N0w_yo1_7nd3rs4and_w80t_1s_3CD5A_pr0b13m}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/12.png" alt="" style="max-width: 80%; height: auto;">

k1跟k2的关系知道了，看似俩不同的数实则只有一个

```python
k2 = (1103515245 * k1 + 12345) % n
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/13.png" alt="" style="max-width: 80%; height: auto;">

根据sign

$ s \cdot k \equiv r \cdot d + h \mod n  $

带入上面k2的构造

也就是说，两条方程能直接把k1解出来

$ (r_2s_1 - r_1s_2a)k_1 \equiv r_2h_1-r_1h_2+r_1s_2b \mod n $

模除法就能把k1求出来

```python
import hashlib
from ecdsa import SECP256k1

curve = SECP256k1
G = curve.generator

MSG1 = b"transaction: send 100 coins to Alice"
MSG2 = b"transaction: send 200 coins to Bob"

n = int(curve.order)
r1 = 12059614643313715518179056037423865118603218806601913779405198273786991902670
h1 = int.from_bytes(hashlib.sha256(MSG1).digest(), "big")
s1 = 704937532473776589212663884857335051668628375005800261359490127305384153603
r2 = 41336494160904958208096843371193337039561104152324409175033310862697182801653
h2 = int.from_bytes(hashlib.sha256(MSG2).digest(), "big")
s2 = 66495514887265038396725232037764002756324463982228626983176984446145194054095

a = 1103515245
b = 12345


coef = (r2 * s1 - r1 * s2 * a) % n
rhs = (r2 * h1 - r1 * h2 + r1 * s2 * b) % n
k1 = rhs * pow(coef, -1, n) % n

print(f"k1 = {k1}")
print(f"k2 = {(a * k1 + b) % n}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/14.png" alt="" style="max-width: 80%; height: auto;">

然后根据求s的方式以及第一条签名，直接把私钥d求出来就行了

```python
d = (s * pow(pow(k, -1, n), -1, n) - h) * pow(r, -1, n) % n
```

也就是说

```python
d = (s * k - h) * pow(r, -1, n) % n
```

```python
import hashlib
from ecdsa import SECP256k1

curve = SECP256k1
MSG1 = b"transaction: send 100 coins to Alice"

s1 = 704937532473776589212663884857335051668628375005800261359490127305384153603
r1 = 12059614643313715518179056037423865118603218806601913779405198273786991902670

n = int(curve.order)
h1 = int.from_bytes(hashlib.sha256(MSG1).digest(), "big")

k1 = 94229415842415268549289695145765628905984193741683657303937969493644184706281
k2 = 101418766739056597045051989822876968770807582727396533387511520582711573784337

d = (s1 * k1 - h1) * pow(r1, -1, n) % n

print(f"d = {d}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/15.png" alt="" style="max-width: 80%; height: auto;">

现在私钥也有了

```python
import hashlib
from Crypto.Cipher import AES

nonce = bytes.fromhex("e0592c41ff59593022d92ab4")
ciphertext = bytes.fromhex("be3443726c2d3d2ce10095358a3e064dcacdd69b33205fd7b71f92ae507b56fd9947bf1a81afc6d1aa87d59db67a")
tag = bytes.fromhex("9feb6d811010f46124bc7e6c15a0cd90")

d = 68291843267608778719351455352927282410380788013843673662805709091306110001295
key = hashlib.sha256(d.to_bytes(32, "big")).digest()

cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
flag = cipher.decrypt_and_verify(ciphertext, tag)

print(flag)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/16.png" alt="" style="max-width: 80%; height: auto;">

### 04 doxc坏了？
#### 题目
打开文件有惊喜哦！！！


<a href="/Download/WpCTF/Comp/P26/Cr/doxc%E5%9D%8F%E4%BA%86%EF%BC%9F.zip" download>
    文件
</a>

#### 答案
PCTF{Db2R9bfqt4oVaXIjIxX1q9INqNX8mtL4}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/17.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/18.png" alt="" style="max-width: 80%; height: auto;">

这里告诉我们文件布局

文件头分别存着：

4字节MAGIC、4字节Version、8字节data长度、16字节salt

4 * 16字节的commitment

4 * 16字节的iv_plain

4 * 16字节的iv_cipher

然后后面就是加密正文了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/19.png" alt="" style="max-width: 80%; height: auto;">

密文每64字节是一个block

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/20.png" alt="" style="max-width: 80%; height: auto;">

unpack把每16个字节按小端读成一个整数

```python
from pathlib import Path
import hashlib

base = Path(__file__).resolve().parent / "doxc坏了？"

data = (base / "broken.docx").read_bytes()

salt = data[16:32]
commitments = [data[32:48], data[48:64], data[64:80], data[80:96]]
ivps = [data[96:112], data[112:128], data[128:144], data[144:160]]
ivcs = [data[160:176], data[176:192], data[192:208], data[208:224]]
cipher = data[224:]

commitments = [int.from_bytes(x, "little") for x in commitments]
ivps = [int.from_bytes(x, "little") for x in ivps]
ivcs = [int.from_bytes(x, "little") for x in ivcs]
blocks = [cipher[i:i + 64] for i in range(0, len(cipher), 64)]
 
exponents = [30734849134914007011554370963426525157, 34130458658931605694507689262521426426, 14915866354653667149400108844351490009, 69656086767542113573343039956298154755]
key = (267650748010896964673876993450278472032, 107604246171146128680046156226002130567, 296500897221648062821796569156532390582, 219775255774632818529210135288722479843)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/21.png" alt="" style="max-width: 80%; height: auto;">

加密的顺序是自定义的，那么首先我们需要先尝试获取key

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/22.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/23.png" alt="" style="max-width: 80%; height: auto;">

key源于exponents，exponents可以通过commitments获取

UNIT_BASE跟MOD都是明文信息

exponent肯定唯一，因为此处阶为$ 2^{126} $，而exponent的范围刚好就是$ 1 \sim 2^{126} $，一个周期，因此能求出来唯一解

```python
from sympy.ntheory import discrete_log

exponents = []
for y in commitments:
    x = discrete_log(MOD, y, UNIT_BASE)
    assert pow(UNIT_BASE, x, MOD) == y

    exponents.append(x)

print(f"exponents = {exponents}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/24.png" alt="" style="max-width: 80%; height: auto;">

于是就能得到key

```python
def unpack_vector(data: bytes):
    if len(data) != 64:
        raise ValueError("a vector must contain exactly 64 bytes")
    return tuple(int.from_bytes(data[i:i + 16], "little") for i in range(0, 64, 16))

def derive_key(exponents, salt: bytes):
    material = b"".join(value.to_bytes(16, "little") for value in exponents)
    digest = hashlib.shake_256(b"PCTF-DOCX-KEY\x00" + salt + material).digest(64)
    return unpack_vector(digest)

key = derive_key(exponents, salt)
print(f"key = {key}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/25.png" alt="" style="max-width: 80%; height: auto;">

```python
def pack_vector(values) -> bytes:
    return b"".join((value & MASK).to_bytes(16, "little") for value in values)

def derive_order(key, salt: bytes, count: int):
    key_bytes = pack_vector(key)

    def score(index: int):
        return hashlib.sha256(
            b"PCTF-DOCX-ORDER\x00" + key_bytes + salt + index.to_bytes(8, "little")
        ).digest()

    return sorted(range(count), key=score)

order = derive_order(key, salt, len(blocks))
print(f"order = {order}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/26.png" alt="" style="max-width: 80%; height: auto;">

得到order

然后就可以开始逆加密了

这其中还有一个scramble，outer_forward与outer_backrward互为逆，因此需要逆的就是polynomial_layer

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/27.png" alt="" style="max-width: 80%; height: auto;">

这玩意先对输入进行一次线性变换，然后给俩非线性项分别乘了2跟4

由于存在因子2跟4，因此这俩一个不影响低1位，一个不影响低2位，因此可以利用其逐位还原

```python
from pathlib import Path

from arutiko.ImmiC import rol128

base = Path(__file__).resolve().parent / "doxc坏了？"

data = (base / "broken.docx").read_bytes()

salt = data[16:32]
commitments = [data[32:48], data[48:64], data[64:80], data[80:96]]
ivps = [data[96:112], data[112:128], data[128:144], data[144:160]]
ivcs = [data[160:176], data[176:192], data[192:208], data[208:224]]
cipher = data[224:]

commitments = [int.from_bytes(x, "little") for x in commitments]
ivps = [int.from_bytes(x, "little") for x in ivps]
ivcs = [int.from_bytes(x, "little") for x in ivcs]
blocks = [cipher[i:i + 64] for i in range(0, len(cipher), 64)]
 
exponents = [30734849134914007011554370963426525157, 34130458658931605694507689262521426426, 14915866354653667149400108844351490009, 69656086767542113573343039956298154755]
key = (267650748010896964673876993450278472032, 107604246171146128680046156226002130567, 296500897221648062821796569156532390582, 219775255774632818529210135288722479843)
order = [291, 207, 27, 515, 65, 168, 248, 355, 10, 105, 433, 548, 345, 59, 563, 202, 362, 402, 95, 268, 344, 327, 149, 28, 187, 37, 568, 524, 117, 448, 297, 212, 485, 353, 386, 278, 312, 392, 17, 259, 304, 54, 77, 365, 571, 194, 69, 490, 491, 494, 437, 520, 277, 504, 432, 555, 335, 137, 500, 301, 191, 57, 339, 1, 602, 139, 567, 513, 19, 49, 133, 575, 544, 569, 495, 562, 452, 446, 101, 453, 445, 46, 492, 592, 528, 373, 558, 161, 118, 219, 384, 273, 545, 243, 381, 274, 108, 532, 11, 286, 499, 264, 215, 199, 326, 553, 540, 272, 539, 208, 416, 211, 147, 484, 159, 201, 330, 590, 396, 134, 236, 530, 554, 136, 227, 435, 43, 418, 516, 196, 489, 398, 82, 428, 450, 423, 357, 71, 343, 261, 572, 104, 466, 290, 395, 181, 426, 74, 190, 303, 193, 397, 67, 565, 375, 388, 25, 314, 430, 422, 100, 170, 229, 3, 150, 380, 427, 148, 126, 349, 140, 463, 475, 249, 32, 80, 378, 182, 407, 36, 310, 26, 91, 250, 477, 7, 324, 483, 521, 522, 480, 531, 289, 185, 154, 21, 165, 34, 129, 556, 221, 364, 467, 588, 58, 73, 285, 331, 235, 218, 471, 30, 595, 488, 177, 125, 244, 258, 414, 431, 198, 279, 403, 325, 333, 391, 35, 486, 576, 351, 99, 511, 497, 179, 387, 210, 478, 440, 180, 230, 508, 217, 18, 589, 158, 593, 346, 24, 251, 119, 537, 275, 332, 419, 176, 410, 70, 525, 296, 439, 570, 454, 256, 376, 316, 173, 2, 458, 163, 5, 541, 189, 549, 498, 223, 29, 45, 367, 87, 233, 39, 282, 371, 510, 552, 299, 546, 51, 470, 239, 320, 579, 481, 280, 359, 594, 337, 192, 245, 601, 383, 461, 372, 115, 370, 550, 52, 319, 16, 98, 547, 369, 294, 241, 97, 352, 214, 33, 206, 13, 561, 42, 68, 271, 48, 315, 23, 124, 157, 222, 200, 81, 586, 61, 38, 399, 121, 417, 238, 459, 216, 60, 535, 20, 12, 167, 587, 309, 226, 145, 322, 276, 6, 224, 62, 424, 107, 175, 413, 584, 106, 166, 598, 308, 438, 64, 171, 160, 482, 66, 265, 538, 15, 512, 354, 242, 88, 135, 228, 444, 128, 89, 92, 436, 385, 109, 329, 526, 429, 114, 72, 302, 473, 113, 174, 580, 164, 529, 162, 394, 260, 509, 573, 457, 564, 505, 559, 465, 425, 305, 517, 476, 557, 78, 96, 253, 186, 434, 469, 142, 102, 358, 153, 317, 232, 55, 493, 374, 122, 566, 220, 409, 543, 76, 41, 143, 347, 131, 523, 420, 184, 382, 267, 4, 506, 110, 8, 120, 266, 514, 75, 560, 318, 464, 197, 334, 533, 479, 138, 254, 152, 172, 0, 141, 600, 472, 94, 583, 340, 132, 441, 255, 183, 551, 111, 205, 295, 412, 298, 451, 287, 313, 501, 421, 356, 281, 442, 155, 400, 40, 404, 603, 574, 534, 408, 144, 116, 502, 411, 252, 449, 348, 599, 195, 292, 455, 406, 328, 582, 84, 269, 487, 519, 577, 542, 169, 130, 234, 209, 156, 178, 581, 307, 262, 460, 456, 79, 323, 288, 578, 342, 389, 240, 270, 127, 474, 283, 86, 85, 360, 56, 93, 246, 293, 63, 597, 368, 50, 213, 306, 237, 350, 257, 536, 284, 90, 390, 9, 321, 527, 447, 300, 188, 247, 338, 401, 415, 503, 311, 462, 225, 591, 31, 366, 112, 14, 336, 231, 443, 393, 123, 361, 22, 203, 263, 47, 585, 379, 204, 341, 363, 596, 468, 53, 103, 146, 44, 507, 518, 151, 83, 377, 496, 405]

MOD = 1 << 128
MASK = MOD - 1
LANES = 4

MAGIC = b"DCX2"
VERSION = 3

UNIT_BASE = 0x2FB09295078398D5DF239A6DB9760155
UNIT_ORDER_BITS = 126

INDEX_CONSTANT = (
    0x9E3779B97F4A7C15F39CC0605CEDC835,
    0xD1342543DE82EF95C6BC279692B5CC83,
    0xA24BAED4963EE4079FB21C651E98DF25,
    0xC13FA9A902A6328F91E10DA5C79E7B1D,
)

PLAIN_ROTATIONS = (17, 31, 47, 73)
CIPHER_ROTATIONS = (23, 41, 59, 83)

AFFINE_BIAS = (
    0xA3C59AC3C3D2E1F08796A5B4C3D2E1F0,
    0x1B03738712FAD5C9E7F496A80C31D24B,
    0xC6BC279692B5CC83D1B54A32D192ED03,
    0x91E10DA5C79E7B1DA24BAED4963EE407,
)


def pack_vector(values) -> bytes:
    return b"".join((value & MASK).to_bytes(16, "little") for value in values)


def unpack_vector(data: bytes):
    if len(data) != 64:
        raise ValueError("a vector must contain exactly 64 bytes")
    return tuple(int.from_bytes(data[i:i + 16], "little") for i in range(0, 64, 16))


def outer_forward(values):
    z = [(values[i] + AFFINE_BIAS[i]) & MASK for i in range(LANES)]
    z[0] = (z[0] + 3 * z[1]) & MASK
    z[1] = (z[1] + 5 * z[2]) & MASK
    z[2] = (z[2] + 7 * z[3]) & MASK
    z[3] = (z[3] + 9 * z[0]) & MASK
    return tuple(z)


def outer_backward(values):
    z = list(values)
    z[3] = (z[3] - 9 * z[0]) & MASK
    z[2] = (z[2] - 7 * z[3]) & MASK
    z[1] = (z[1] - 5 * z[2]) & MASK
    z[0] = (z[0] - 3 * z[1]) & MASK
    return tuple((z[i] - AFFINE_BIAS[i]) & MASK for i in range(LANES))


def stage_forward(values):
    z = list(values)
    z[0] = (z[0] + z[1] * z[2]) & MASK
    z[1] = (z[1] + z[2] * z[3]) & MASK
    z[2] = (z[2] + z[3] * z[0]) & MASK
    z[3] = (z[3] + z[0] * z[1]) & MASK
    return tuple(z)


def stage_backward(values):
    z = list(values)
    z[3] = (z[3] - z[0] * z[1]) & MASK
    z[2] = (z[2] - z[3] * z[0]) & MASK
    z[1] = (z[1] - z[2] * z[3]) & MASK
    z[0] = (z[0] - z[1] * z[2]) & MASK
    return tuple(z)



INV3 = (2 * MOD + 1) // 3

def linear_backward(values):
    y0, y1, y2, y3 = values
    s = ((y0 + y1 + y2 + y3) & MASK) * INV3 & MASK
    return ((s - y2) & MASK, (s - y1) & MASK, (s - y3) & MASK, (s - y0) & MASK)


def inv_polynomial(values):
    x = (0, 0, 0, 0)
    for _ in range(128):
        x0, x1, x2, x3 = x
        nl = (
            x0 * x1 + x2 * x2 * x2 + x3 * x3,
            x1 * x2 + x3 * x3 * x3 + x0 * x0,
            x2 * x3 + x0 * x0 * x0 + x1 * x1,
            x3 * x0 + x1 * x1 * x1 + x2 * x2,
        )
        hi = (
            x0 * x0 * x0 * x0 * x0 + x1 * x3,
            x1 * x1 * x1 * x1 * x1 + x2 * x0,
            x2 * x2 * x2 * x2 * x2 + x3 * x1,
            x3 * x3 * x3 * x3 * x3 + x0 * x2,
        )
        rhs = tuple((values[i] - 2*nl[i] - 4*hi[i]) & MASK for i in range(4))
        x = stage_backward(linear_backward(stage_forward(rhs)))
    return x


previous_plain = ivps
previous_cipher = ivcs
result = [b""] * len(order)
for i, ori in enumerate(order):
    encrypted = unpack_vector(blocks[i])

    transformed = tuple(encrypted[lane] ^ rol128(previous_cipher[(lane + 2) % LANES], CIPHER_ROTATIONS[lane]) for lane in range(4))

    mixed = outer_backward(inv_polynomial(outer_forward(transformed)))

    block = tuple(
        (
            mixed[lane]
            - key[(lane + i) % LANES]
            - rol128(previous_plain[(lane + 1) % LANES], PLAIN_ROTATIONS[lane])
            - (i + 1) * INDEX_CONSTANT[lane]
        ) & MASK
        for lane in range(LANES)
    )

    previous_plain = block
    previous_cipher = encrypted

    result[ori] = pack_vector(block)

print(result[0])
(base / "result.docx").write_bytes(b"".join(result))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/28.png" alt="" style="max-width: 80%; height: auto;">

解出来了，那保存一下即可

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/29.png" alt="" style="max-width: 80%; height: auto;">

### 05 ezECDSA
#### 题目
flag使用PCTF包裹


<a href="/Download/WpCTF/Comp/P26/Cr/ECDSA.zip" download>
    文件
</a>

#### 答案
PCTF{c97144e5796a0ba5-3e2002ef32b0f5e8-4b83587b97ab7844}

#### 过程
由于加密公式

$ sk \equiv h+rd \pmod q $

h、s、r都是已知信息

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/30.png" alt="" style="max-width: 80%; height: auto;">

而很不巧的是本题泄露了高位k（也就是k的241位开始的16位），是0xFF00

也就是说，k的范围是

$ 0xff00 \cdot 2^{240} \leq k \leq 0xff01 \cdot 2^{240} $

因此不妨将每一次的$ k_i $记作$ C+x_i $，其中C就是$ 0xff00 \cdot 2^{240} $，$ x_i $就是不知道的低位

于是就可以得到方程

$ x_i \equiv a_id+b_i \pmod q $

也就是说

$ x_i = a_id + b_i - t_iq $

其中

$ a_i = r_is_i^{-1} \mod q $

$ b_i = (h_is_i^{-1} - C) \mod q $

$ t_i $就是某个整数，用来减掉若干个$ q $

a、b俩都能算出来

于是就需要去找一个d，使得给出的22个输出算出来的$ x_i $都小于$ 2^{240} $

由于$ q $是$ 2^{256} $，允许的结果只占$ \frac{1}{65536} $，因此猜错的可能性小，这里使用格算法来实现

为了让数的绝对值更靠近0，因此给$ x_i $减去$ \frac{B}{2} $，这里$ B $就是$ 2^{240} $，令新变量为$ y_i $

$ y_i = a_id + b_i - t_iq - \frac{B}{2} $

由于这玩意在$ -\lvert \frac{B}{2} \rvert \leq y_i \leq \lvert \frac{B}{2} \rvert $之间，相比于q来算很小

可以开始寻找短向量$ (y_1, y_2, y_3, ..., \frac{dB}{q}, B) $

```python
out = [(17757453410032051868141110291096976994528531570818895744083463420587308966642, 22544700717421064978176215370317492704665876957818071097892345713587415632508, 29974000101490574071900893965519612821355715620640554461130926967096767160826),
(97057874168232927094984397794007116768016410550350548979260167131060031651355, 55634229174922173738627484347430960970712328334973588266004892117946766556003, 37401453032792147757779532166875465102387754808595047552445178829235304806929),
(44015901899739190601641210792317852406599263974028149747331788795957807052511, 53483615054243580523864166689000053352461819350276786219027213638906247212844, 52235960000363060859891532098736473816358338060646515491418560035927752188708),
(6365567982110396510439805486947130512225306600464550551373258507529796019096, 55580236333249833428738689981523189880845196634197956610374804716056292651536, 15568409753860057621232692081111975341069313722520122369313091116893633659435),
(110285843003139088142201637099792255819495980219181739952395297156644408969660, 113909222411865948230144706972695268312809128226929906201824120086638917795043, 26804209512178849592937479882191906812014568916690151729591167016184641833968),
(24988208361378274865296275067211597706852925728213902906389335879299987620636, 94022757025439414266413851950622132993642885984476845553033289435068730178799, 88722237148809919083969842353293403435943727947571166171624236103607184112716),
(79933868648096534091291318567368285932633070868415795144469402706860865070393, 17642563740939068559840490138251508400345068890170056860729272110271250168546, 18161894197356329936790200246883966569997552823290742922037957159608955779866),
(38547390939775752259442509227995697494909733946754902236692998532353516179186, 945484911624638174946610249856688157443022414352782047558921248069266970305, 11212612597561409500954361686054960109490659084615951342893137560352990524442),
(22049555979812117883564147448515158972785611334613549758454526006652642090071, 85619261794360570185453326165501461413270808217620086434820455714889473084093, 76795396622205196056364462215626092261896177747300846262259868273420360325391),
(2746993687751261342411896308207450890818520168727000675699683989067684029939, 93704809236938720031221160930147037752881224265083199072497615278627325554569, 113578178550010425278052351717975087166461042000394668950872201005368710756731),
(90139558657279671838980333689326355051499323247385697177819971699325239297266, 16135123630254001079312680913034644368149264411616553337865672342012812290769, 85660436847114503954329794432767462405288402518058684994707348903012962709479),
(26088158736952947618151281535145879273044001166690596598024823120209416165202, 1660384884687194286429555859788510593079575887514031414253050173697047626045, 107969693883122546270019123634475510394263856268818244940147666653726045664417),
(85098637202281096292612980721391278493358429205752651369360291034650577229362, 24455006028192967801499217619558797568952054288610833647075707479434295066286, 20895114751138088091498375334089449624746404951226550552388368635527580452473),
(100649571506694744854862338264098245993118229461485824995597162310736014455427, 22064661300844592707085821334386717929928912014916766785017465683781433144492, 86421937181575039504106567184922675974414423866087836870773886882563907650010),
(36698054983447502715498650784151769061787484667124771089091780729081213537492, 74322039124437596957945146606709112932921722995362398583767862069832688064537, 51466589908125559670416785639532735711069544552925843268028517922985595488178),
(38696257517354000236371531670036651805597829699454209744688408628079460702450, 58103925214335765800079259550566423816515057454686427040720196244166600884529, 55616220722165829622442870194055397729574659396418852804857701440810550604276),
(38685044257339087892992385705028472180104142252648311545277171735194932583331, 72049781235990226873436070069629870802103793519539597757364931499244244654422, 73229575348354192661372126375408203533954994608027669214180652065675717772972),
(60185763184724849915023248830748321580344985486251852322473608257417684423819, 24044326407439594608716691861687455804319145777863126138820292549590873822124, 2747323720472480876074571537099046793859264699317145094621561561547092605715),
(97460701517617735212911229148489503616810989476878083550689402451190532705277, 40453526537161537948891701072434459549939733319882924947066770195456457077698, 27171761668905147720388699502768461724348429190760888827385198026284890988267),
(71872104530760965018827900414404187763851836570062459530009019977282804335993, 53696569390676837055937536736370588402024309665897331593559189620080807432818, 79778349552842810816692218301541851031580934167683754868368364684243081576521),
(90199442234507607733406997715081129422882296474638085236631884599051192427838, 4258890796267164889474152801990842587480059961013274394859104586425245947911, 114249673157609557751368490764872599992427309392614744772941791748574585975954),
(901301044877659537293968720645615526603774941837330254766591415659199041704, 12939100768929607253089052891929991654813265216469493682306415944482709956014, 97914639723683207614448097194726669149989340811599983780669670924039368236007)]

q  = 115792089237316195423570985008687907852837564279074904382605163141518161494337
B = (1 << 240)
C = 0xff00 * B

from sage.all import *

ab = []
for r, s, h in out:
    invs = pow(s, -1, q)
    a = r * invs % q
    b = (h * invs - C) % q
    ab.append((a, b))

M = matrix(QQ, 24, 24)
for i in range(22):
    M[i, i] = q
    M[22, i] = ab[i][0]
    M[23, i] = ab[i][1] - B // 2

M[22, 22] = QQ(B) / q
M[23, 23] = B

Mi = (q * M).change_ring(ZZ)
reduced = Mi.LLL()

for row in reduced.rows():
    if abs(row[23]) != q * B:
        continue

    if abs(row[22]) % B != 0:
        continue

    d = (row[22] // B) % q
    print(f"secret = {d}")
```

最后的筛选是因为，构造前的目的是找到短向量

$ (y_1, y_2, y_3, ..., \frac{dB}{q}, B) $

由于转化为了整数（同乘$ q $），倒数两项就变成$ dB $跟$ qB $，这样就能把可能的私钥筛选出来了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/31.png" alt="" style="max-width: 80%; height: auto;">

再用公钥验证一下即可

```python
    if ec_mul(d, G) == (px, py):
        print(f"secret = {d}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/32.png" alt="" style="max-width: 80%; height: auto;">

```python
secret = 4939354686379594290402411192140986919397811352873814685764
body = f"{int(secret):048x}"
print("-".join(body[i:i+16] for i in range(0, 48, 16)))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/33.png" alt="" style="max-width: 80%; height: auto;">

### 06 三拍回声
#### 题目
three！two！one！


<a href="/Download/WpCTF/Comp/P26/Cr/challenge-three_beat.zip" download>
    文件
</a>

#### 答案
PCTF{listen_to_both_echoes_then_split_the_cube}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/34.png" alt="" style="max-width: 80%; height: auto;">

RSA

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/35.png" alt="" style="max-width: 80%; height: auto;">

泄露的信息是h2跟hint

hint是个高精度小数

$ hint = \frac{11 \cdot h_1p+3}{11 \cdot p^2} = \frac{h_1}{p}+\frac{3}{11 \cdot p^2} $

此处p并非私钥，本题的私钥是f跟q

由于p是512位的，因此$ p^2 $是1024位的，而给出的hint才900位左右，截断的误差都高于$ \frac{3}{11 \cdot p^2} $了，因此可以视作几乎没有影响（）

这里使用连分数可以尝试找出$ \frac{h_1}{p} $，利用如下定理

若存在$ \frac{a}{b} $满足$ |H - \frac{a}{b}| < \frac{1}{2b^2} $，则$ \frac{a}{b} $一定会出现在H的渐进分数列表中（具体名词啥意思就不在这里解释了）

很明显，$ \frac{3}{11 \cdot p^2}  $肯定是小于$ \frac{1}{2 \cdot p^2} $的，因此$ \frac{h_1}{p} $肯定在H的渐进分数列表中

```python
from sage.all import *

text = ("0.583173064864855681743965409054814613914660044459996831410581190679598038131503501808115283257701564011224304500692375670647884537837572703276964823419960026190409507347494979473706955878550597804507350105041630520953519919768782910805848795773252139185640274348687918882618547616224176674180551314186143548176634697601761891955538433416452544320296942265393078620938030212242920661036601217092937502530355186404490512037167538368867204745139475683374618867259815548232881081371536570808465349446533538115191041853747969466111677479395752278790416532542776594442642335418914748143493341087490416672521433932694150640445802556947338142210871767152242536086205260325330765989979719157423846643480192041674565709974444498117635727707402403297913470256962354765636367629534072253635928675646342188005005883799224834820224677614163801848733066282281048614557991334422769405359902250973382910589919901725486")
whole, digits = text.split(".")
H = QQ(ZZ(whole + digits)) / (10**len(digits))


for fraction in continued_fraction(H).convergents():
    num = fraction.numerator()
    den = fraction.denominator()

    if den.nbits() == 512:
        print(f"num = {num}")
        print(f"den = {den}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/36.png" alt="" style="max-width: 80%; height: auto;">

就这一个，那就是它了

然后开始找g1跟g2

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/37.png" alt="" style="max-width: 80%; height: auto;">

现在h1跟h2都知道了，p也知道了

由题

$ h_1 \equiv g_1f^{-1} \mod p $，$ h_2 \equiv g_2f^{-1} \mod p $

俩式子同时乘$ f $，$ h $跟$ f $再交换一下位置，再两式相减

$ h_1^{-1}g_1 \equiv h_2^{-1}g_2 \mod p $

$ (h_1^{-1}h_2)g_1 \equiv g_2 \mod p $

跟上题一样，相比于p，g1 g2都很小

可构造格

$ \begin{pmatrix}
1 & h_1^{-1}h_2 \\
0 & p
\end{pmatrix}
 $

因为这玩意

$ g_1(1,(h_1^{-1}h_2))-k(0,p)=(g_1,(h_1^{-1}h_2)g_1-kp)=(g_1,g_2)
 $

```python
h1 = 4811955095793736622256000479185857079971083171054626473120700480929948963928704657723454926801315217897662172197004679939710351248686405821587778688365025
h2 = 637211868813181911433292168850615844864307263654163360453140439806532101548856237909702577941524322110311634472772111234876179291517348497067552701471937
p = 8251332898766264833516199903723192105985240355503226325211795204307717906004249988243481362168282855077187692134338227673879300096073083330068580290549533

t = (h2 * pow(h1, -1, p)) % p

M = matrix(ZZ, [
    [1, t],
    [0, p],
])

reduced = M.LLL()
print(reduced)
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/38.png" alt="" style="max-width: 80%; height: auto;">

很明显第二行太大了，取第一行俩，取反一下就行了

```python
f0 = g2 * pow(h2, -1, p) % p
while (f0 < (1 << 512)):
    if (f0 >= (1 << 511)):
        print(f"f = {f0}")
        
    f0 += p
```

算f

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/39.png" alt="" style="max-width: 80%; height: auto;">

然后开始还原

由于这题的e = 3没有逆元，因此不能按照正常的方式来解

既已知

$ m^3 \equiv c \mod n $，即$ m^3 \equiv c \mod fq $

因此可以分别求解$ \mod f $、$ \mod q $两种情况下的所有根$ root_f $、$ root_q $

因此就有

$ root_f \equiv m \mod f $

$ root_q \equiv m \mod q $

然后用CRT把m拼出来

```python
f = 10263899234276755381863221905807787559301400354842807906108467860609606471160781660609792687536464570683344831690666535412178780669036249249714242932990069
n = 74659903133299666444084667969569231133924712895947629230114281670355873589295562716003451855704115266414303403463458510916667355560251427654599586341356783717558764263796372920012333507721002782255130743891155604370408768486544323686563011945764476188929630538236260027007751455016373884358286590062955820531
e = 3
c = 51796752364491173175473221907190435646587893181110750802095737853733450273840635100389447304838810244983202028030488165581793879098759986792070668454225820981748071751475636439126265166527752821700670217630514520250541120759761334204756455443197331048905494641391596500806443028645539180218840287033089818212

q = n // f

rfs = Mod(c, f).nth_root(3, all = True)
rqs = Mod(c, q).nth_root(3, all = True)

for rf, rq in product(rfs, rqs):
    m = CRT([ZZ(rf), ZZ(rq)], [ZZ(f), ZZ(q)])
    print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/40.png" alt="" style="max-width: 80%; height: auto;">

### 07 余数同源
#### 题目
审计人员截获了一批由归档服务生成的双重加密记录。开发者声称，即使其中一个公钥系统未来出现问题，另一层加密也足以保护记录。


<a href="/Download/WpCTF/Comp/P26/Cr/%E4%BD%99%E6%95%B0%E5%90%8C%E6%BA%90.zip" download>
    文件
</a>

#### 答案
PCTF{HuPcfaUtNumLuBKOWsehy5EYsyiVbNBK}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/41.png" alt="" style="max-width: 80%; height: auto;">

paillier的随机数被复用了

相邻的两个随机数用了同一个

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/42.png" alt="" style="max-width: 80%; height: auto;">

虽然这个随机数被一个由token得出的东西处理过，但是token跟n本身都是公开的，因此约等于没处理

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/43.png" alt="" style="max-width: 80%; height: auto;">

很可惜的是，输出被打乱了，不过问题也不大，反正只有36个，枚举就行

原本的paillier加密是（记rerandomizer为ρ）

$ C \equiv g^M(rρ)^N \mod N $

因此如果要去掉rerandomizer就是对C乘上ρ在N下的逆元即可

```python
with output.open("r", encoding="utf-8") as file:
    data = json.load(file)

N = int(data["paillier_n"], 16)
g = int(data["paillier_g"], 16)
rsa_n = int(data["rsa_n"], 16)
e = data["rsa_e"]
samples = data["samples"]

normalizeds = []
for item in samples:
    token = bytes.fromhex(item["token"])
    ciphertext = int(item["paillier"], 16)
    rsa_ciphertext = int(item["rsa"], 16)

    rerandomizer = int.from_bytes(sha512(b"PCTF-rerandomize-v2\x00" + token).digest(), "big") % N

    normalized = ciphertext * pow(pow(rerandomizer, N, N * N), -1, N * N) % (N * N)

    normalizeds.append(normalized)


pairs = []

for i in range(len(normalizeds)):
    for j in range(i + 1, len(normalizeds)):
        if normalizeds[i] % N == normalizeds[j] % N:
            pairs.append((i, j))

print(pairs)
print(len(pairs))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/44.png" alt="" style="max-width: 80%; height: auto;">

对的，5对

然后用这5对，由于每一对的随机数都是一样的，俩相除一下

$ \frac{C_1}{C_2} \equiv \frac{g^{M_1}}{g^{M_2}} = g^{M_1 - M_2} \mod N $

随机数就被消掉了，因此消息M1、M2间的差也就能求出来了

由于$ g=1+\alpha N $，因此$ g^\Delta \equiv(1+\alpha N)^\Delta \equiv1+\alpha\Delta N\pmod{N^2} $，这里$ \Delta $就是$ M_1 - M_2 $

```python
for i, j in pairs:
    ratio = normalizeds[i] * pow(normalizeds[j], -1, N2) % N2

    delta = ((ratio - 1) // N * a_inv) % N

    if delta > N // 2:
        delta -= N

    print((i, j, delta))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/45.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/46.png" alt="" style="max-width: 80%; height: auto;">

这里的消息源于这个

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/47.png" alt="" style="max-width: 80%; height: auto;">

这俩都能根据token算出来

因此

$ \Delta=mul_i m_i+off_i-mul_jm_j-off_j
 $

也就是说

$ m_j=\frac{mul_i m_i+off_i-off_j-\Delta}{mul_j} $

得到了俩消息间的关系

```python
    token_i = bytes.fromhex(samples[i]["token"])
    token_j = bytes.fromhex(samples[j]["token"])

    ui, vi, _ = derive_public_parameters(token_i, N)
    uj, vj, _ = derive_public_parameters(token_j, N)

    K = vi - vj - delta
```

此时的关于mi的式子就是

$ u_jm_j=u_im_i+K $

也就是

$ m_j=\frac{u_ix+K}{u_j} $

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/48.png" alt="" style="max-width: 80%; height: auto;">

同时rsa对message也是同样的处理方式

```python
    Ai, Bi = derive_rsa_parameters(token_i)
    Aj, Bj = derive_rsa_parameters(token_j)

    ci = int(samples[i]["rsa"], 16)
    cj = int(samples[j]["rsa"], 16)
```

$ c_i\equiv(A_i m_i+B_i)^5\pmod{n}
 $

这就是rsa对消息一的加密

也就是说方程

$ (A_i m_i+B_i)^5-c_i\equiv0\pmod n $

同理第二条消息就是

$ (A_jm_j+B_j)^5-c_j\equiv0\pmod n $

带入上面那个mj的式子，得到

$ \bigl(A_j(u_im_i+K)+B_ju_j\bigr)^5-c_ju_j^5 \equiv0\pmod n $

因此得到了俩关于mi的方程

$ \begin{cases}
(A_i m_i+B_i)^5-c_i &\equiv0\pmod n \\
\bigl(A_j(u_im_i+K)+B_ju_j\bigr)^5-c_ju_j^5 &\equiv0\pmod n
\end{cases} $

```python
    R = PolynomialRing(Zmod(rsa_n), "x")
    x = R.gen()

    F = (Ai * x + Bi)**5 - ci
    G = (Aj * (ui * x + K) + Bj * uj)**5 - cj * uj**5

    common = poly_gcd(F, G).monic()
    print(common)
```

sage解方程，得到的common就是多项式的共同因子$ x-m_i $

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/49.png" alt="" style="max-width: 80%; height: auto;">

得出了5个消息

```python
    mi = int(-common[0]) % rsa_n
    mj = (ui * mi + K) // uj

    for m in (mi, mj):
        plain = int(m).to_bytes(96, "big")
        print(plain)
```

还原即可

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/50.png" alt="" style="max-width: 80%; height: auto;">

#### 完整代码
```python
from sage.all import PolynomialRing, Zmod
import json
from hashlib import sha512
from pathlib import Path

base = Path("/mnt/d/__Work_Station/_Codex/CTF/余数同源")

output = (base / "output.json")

with output.open("r", encoding="utf-8") as file:
    data = json.load(file)

N = int(data["paillier_n"], 16)
g = int(data["paillier_g"], 16)
rsa_n = int(data["rsa_n"], 16)
e = data["rsa_e"]
samples = data["samples"]

N2 = N * N
a_inv = pow((g - 1) // N, -1, N)

def derive_public_parameters(token, modulus):
    digest = sha512(b"PCTF-record-mask-v2\x00" + token).digest()
    multiplier = 2 + digest[0] % 11
    offset = int.from_bytes(digest[1:17], "big")
    rerandomizer = int.from_bytes(
        sha512(b"PCTF-rerandomize-v2\x00" + token).digest(), "big"
    ) % modulus
    return multiplier, offset, rerandomizer

def derive_rsa_parameters(token):
    digest = sha512(b"PCTF-rsa-coordinate-v3\x00" + token).digest()
    multiplier = 2 + digest[0] % 13
    offset = int.from_bytes(digest[1:17], "big")
    return multiplier, offset

normalizeds = []
for item in samples:
    token = bytes.fromhex(item["token"])
    ciphertext = int(item["paillier"], 16)
    rsa_ciphertext = int(item["rsa"], 16)

    rerandomizer = int.from_bytes(sha512(b"PCTF-rerandomize-v2\x00" + token).digest(), "big") % N

    normalized = ciphertext * pow(pow(rerandomizer, N, N2), -1, N2) % (N2)

    normalizeds.append(normalized)

pairs = []

for i in range(len(normalizeds)):
    for j in range(i + 1, len(normalizeds)):
        if normalizeds[i] % N == normalizeds[j] % N:
            pairs.append((i, j))


def poly_gcd(f, g):
    while g:
        f, g = g, f % g
    return f.monic()

for i, j in pairs:
    ratio = normalizeds[i] * pow(normalizeds[j], -1, N2) % N2

    delta = ((ratio - 1) // N * a_inv) % N

    if delta > N // 2:
        delta -= N

    token_i = bytes.fromhex(samples[i]["token"])
    token_j = bytes.fromhex(samples[j]["token"])

    ui, vi, _ = derive_public_parameters(token_i, N)
    uj, vj, _ = derive_public_parameters(token_j, N)

    K = vi - vj - delta

    Ai, Bi = derive_rsa_parameters(token_i)
    Aj, Bj = derive_rsa_parameters(token_j)

    ci = int(samples[i]["rsa"], 16)
    cj = int(samples[j]["rsa"], 16)

    R = PolynomialRing(Zmod(rsa_n), "x")
    x = R.gen()

    F = (Ai * x + Bi)**5 - ci
    G = (Aj * (ui * x + K) + Bj * uj)**5 - cj * uj**5

    common = poly_gcd(F, G).monic()
    # print(common)

    mi = int(-common[0]) % rsa_n
    mj = (ui * mi + K) // uj

    for m in (mi, mj):
        plain = int(m).to_bytes(96, "big")
        print(plain)
```

### 08 抹零
#### 题目
账房先生从不记零头，密钥也交给了真正的安全随机源。

他留下八张小票，又顺手导出了一份事后审计日志。

“系数没留，零头没记，这账总查不回来了吧？”


<a href="/Download/WpCTF/Comp/P26/Cr/challenge-zero.zip" download>
    文件
</a>

#### 答案
PCTF{5mall_3h@ng3_ca0_ba1an7e_t7e_w7ol4_l3dge2}

#### 过程
<!-- 这是一个链接，标题为：https://zhuanlan.zhihu.com/p/599672127 -->
[https://zhuanlan.zhihu.com/p/599672127](https://zhuanlan.zhihu.com/p/599672127)

此为MT19937伪随机算法的描述

python的random.Random即使用MT19937

简单来说就是，这玩意会维护个624位的状态向量，而我们有624个通过这个算法输出的结果，因此可以直接把这个伪随机的状态反推出来

每次取32位随机的时候，都会按序从中选取一个状态值，经过一系列已知变化后retn出来，因此有一个输出就能反推出一个状态值

当状态值耗尽时会进行一次twist变化，大致如下

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/51.png" alt="" style="max-width: 80%; height: auto;">

但是呢，y >> 1 后，最高位必然是0，而异或的那个值最高位是1，因此只要最高位是1就证明有异或，并且最低位是1，反之亦然，因此丢失的最低位也就回来了

每次参与运算的是该状态的最高1位以及下一个的最低31位

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/52.png" alt="" style="max-width: 80%; height: auto;">

这玩意最开始消耗了8个256也就是64个32

也就是说最开始有64个状态被消耗

因此得到的624个audit，是第一轮的560个，加上twist后的64个，而需要的就是第一轮的前64个状态值

根据twist还原y很简单，每个y存的是本次的最高位跟下次的前31位

于是第1个到第63个就能求出来了

```python
def reverse_right(x, bit, mask = 0xffffffff):
    tmp = x 
    for _ in range(32 // bit):
        tmp = x ^ ((tmp >> bit) & mask)
    return tmp

def reverse_left(x, bit, mask = 0xffffffff):
    tmp = x 
    for _ in range(32 // bit):
        tmp = x ^ ((tmp << bit) & mask)
    return tmp

state = []
for a in audit:
    a = reverse_right(a, 18)
    a = reverse_left(a, 15, 4022730752)
    a = reverse_left(a, 7, 2636928640)
    a = reverse_right(a, 11)
    state.append(a)

S = state[:560]
T = state[560:]
```

先得到状态值

```python
S = state[:560]
T = state[560:]

next_low = 0
S64 = []
for i in range(64):
    mix = T[i] ^ S[i + 397 - 64]
    highest = mix >> 31

    if highest:
        mix ^= 0x9908b0df

    y = ((mix << 1) | highest) & 0xffffffff

    S64.append(next_low | (y & 0x80000000))
    next_low = y & 0x7fffffff
```

然后计算目标状态值的1 - 63

```python
mix = S[623 - 64] ^ S[396 - 64]

lowest = mix >> 31
if lowest:
    mix ^= 0x9908b0df

y = ((mix << 1) | lowest) & 0xffffffff

S64[0] |= y & 0x7fffffff
```

对于0位，同理即可

```python
def temper(y):
    y ^= y >> 11
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= y >> 18
    return y & 0xffffffff

outputs = [temper(s) for s in S64]

a_values = []
for i , rec in zip(range(0, 64, 8), receipts):
    value = sum(outputs[i + j] << (32 * j) for j in range(8)) % p

    a_values.append(value)
```

然后这样就能把8个a都求出来了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/53.png" alt="" style="max-width: 80%; height: auto;">

由于原题这里只知道a * secret % p后的高位，需要通过8个方程来约束secret

还是一样，设低位部分为$ x_i $

因此

$ a_i \cdot sec_i \mod p = 2^{192} \cdot rec_i + x_i  $

即

$ x_i=a_i s+b_i-t_i p
 $，其中$ b_i = -rec_i \cdot 2^{192} $，$ t_i $还是一样，代表减去若干个p

希望值的绝对值更为逼近0，因此让式子左右两边同时减去$ \frac{B}{2},B=2^{192} $，

即

$ e_i=x_i- \frac{B}{2} =a_i s+b_i-\frac{B}{2}-t_i p $

希望$ e_i $尽可能的小，因此构造一个 (8 + 2) * (8 + 2) 的矩阵

```python
B = 1 << 192
n = len(receipts)

M = matrix(QQ, n + 2, n + 2)

for i in range(n):
    M[i, i] = p
    M[n, i] = a_values[i]
    M[n + 1, i] = -receipts[i] * B - B // 2

M[n, n] = QQ(B) / p
M[n + 1, n + 1] = B

Mi = (p * M).change_ring(ZZ)
reduced = Mi.LLL()
```

由于整体乘上了p，因此目标向量为

$ (pe_1,pe_2\ldots,pe_8,sB,pB)
 $

那么就找最后一项为$ \pm pB $的向量，其倒数第二项除以$ B $即为目标secret

```python
for r in reduced.rows():
    if abs(r[9]) != p * B:
        continue

    if r[9] < 0:
        r = -r

    if r[8] % B != 0:
        continue

    secret = int(r[8] // B) % p

    if not all(((a * secret) % p) >> 192 == rec for a, rec in zip(a_values, receipts)):
        continue

    print(f"secret = {secret}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/54.png" alt="" style="max-width: 80%; height: auto;">

```python
    pad = shake_256(secret.to_bytes(32, "big")).digest(len(ct))
    flag = bytes(x ^ y for x, y in zip(ct, pad))

    print(flag)
```

然后解即可

#### 完整代码
```python
from sage.all import matrix, QQ, ZZ 
import json
from hashlib import shake_256
from pathlib import Path

base = Path("/mnt/d/__Work_Station/_Codex/CTF/challenge-zero")

output = (base / "output.json")

with output.open("r", encoding="utf-8") as file:
    data = json.load(file)

audit = data["audit"]
receipts = data["receipts"]
ct = bytes.fromhex(data["ct"])
p = 2**255 - 19


def reverse_right(x, bit, mask = 0xffffffff):
    tmp = x 
    for _ in range(32 // bit):
        tmp = x ^ ((tmp >> bit) & mask)
    return tmp

def reverse_left(x, bit, mask = 0xffffffff):
    tmp = x 
    for _ in range(32 // bit):
        tmp = x ^ ((tmp << bit) & mask)
    return tmp

state = []
for a in audit:
    a = reverse_right(a, 18)
    a = reverse_left(a, 15, 4022730752)
    a = reverse_left(a, 7, 2636928640)
    a = reverse_right(a, 11)
    state.append(a)

S = state[:560]
T = state[560:]

next_low = 0
S64 = []
for i in range(64):
    mix = T[i] ^ S[i + 397 - 64]
    highest = mix >> 31

    if highest:
        mix ^= 0x9908b0df

    y = ((mix << 1) | highest) & 0xffffffff

    S64.append(next_low | (y & 0x80000000))
    next_low = y & 0x7fffffff

mix = S[623 - 64] ^ S[396 - 64]

lowest = mix >> 31
if lowest:
    mix ^= 0x9908b0df

y = ((mix << 1) | lowest) & 0xffffffff

S64[0] |= y & 0x7fffffff


def temper(y):
    y ^= y >> 11
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= y >> 18
    return y & 0xffffffff

outputs = [temper(s) for s in S64]

a_values = []
for i , rec in zip(range(0, 64, 8), receipts):
    value = sum(outputs[i + j] << (32 * j) for j in range(8)) % p

    a_values.append(value)

B = 1 << 192
n = len(receipts)

M = matrix(QQ, n + 2, n + 2)

for i in range(n):
    M[i, i] = p
    M[n, i] = a_values[i]
    M[n + 1, i] = -receipts[i] * B - B // 2

M[n, n] = QQ(B) / p
M[n + 1, n + 1] = B

Mi = (p * M).change_ring(ZZ)
reduced = Mi.LLL()

for r in reduced.rows():
    if abs(r[9]) != p * B:
        continue

    if r[9] < 0:
        r = -r

    if r[8] % B != 0:
        continue

    secret = int(r[8] // B) % p

    if not all(((a * secret) % p) >> 192 == rec for a, rec in zip(a_values, receipts)):
        continue

    pad = shake_256(secret.to_bytes(32, "big")).digest(len(ct))
    flag = bytes(x ^ y for x, y in zip(ct, pad))

    print(flag)
```

### 09 签名的艺术
#### 题目（动态）
运维小哥抓了一份内网流量包,里面好像藏着某个内部 API 的调用记录。

听说只要拿到 admin 权限就能拿到好东西……


<a href="/Download/WpCTF/Comp/P26/Cr/challenge-art_of_sign.zip" download>
    文件
</a>

#### 答案
PCTF{Leng7H_3xT3NSl0n_47t4CK_ma5T3R}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/55.png" alt="" style="max-width: 80%; height: auto;">

注意到，存在俩verify

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/56.png" alt="" style="max-width: 80%; height: auto;">

一个回复OK，一个回复403

两条分别如下

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/57.png" alt="" style="max-width: 80%; height: auto;">

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/58.png" alt="" style="max-width: 80%; height: auto;">

这里面有俩不同，首先是签名内容不同，然后还有符号，前者用%3D替代了=

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/59.png" alt="" style="max-width: 80%; height: auto;">

看文档

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/60.png" alt="" style="max-width: 80%; height: auto;">

也就是说，这里sign是计算key + data后的md5

本题利用的漏洞即是如此，利用长度扩展的弱点，可以在后面继续追加信息

具体如下

由于所有的哈希都是分块验证的，每一块都会获得一个状态

因此如果获取到中间的某个状态验证完的哈希值，攻击者可以在追加完padding（用来规格化大小的）后，继续往后追加新的信息，如果服务器识别到两个相同的信息会优先读取后者，那么就可以以此攻击服务器获取权限

前面已经有了一次验证正确的例子

```python
import requests
from urllib.parse import quote
import HashTools

url = "http://challenge1.pctf.top:24622/api/verify"
data = b"role=guest&action=view"
sign = "c9b6b53f9432efb8b460ca658760a1ab"
append_data = b"&admin=true"

for key_len in range(1, 128):
    magic = HashTools.new("md5")
    
    new_data, new_sig = magic.extension(secret_length = key_len, original_data = data, append_data = append_data, signature = sign)
    
    encoded_data = quote(new_data)
    new_url = f"{url}?data={encoded_data}&sign={new_sig}"

    print(f"len = {key_len}:")

    try:
        req = requests.get(new_url, timeout = 5)

        if ( ("normal user" not in req.text.lower()) & ("invalid" not in req.text.lower()) ):
            print(f"request = {req.text}")
            break

    except Exception as e:
        print(f"error: {e}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/61.png" alt="" style="max-width: 80%; height: auto;">

### 10 线性余波
#### 题目
某设备使用三个 LFSR 组合生成密钥流。开发者认为原始输出的统计特征不够安全，于是在每 64 位输出后增加了一层线性混合。但这真的完美吗？


<a href="/Download/WpCTF/Comp/P26/Cr/%E7%BA%BF%E6%80%A7%E4%BD%99%E6%B3%A2.zip" download>
    文件
</a>

#### 答案
PCTF{ou0T2hxuyPDpI0UOOrIXumhIAF6HExQd}

#### 过程
<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/62.png" alt="" style="max-width: 80%; height: auto;">

密钥的生成依赖三个状态

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/63.png" alt="" style="max-width: 80%; height: auto;">

加密是异或，直接复用就行了

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/64.png" alt="" style="max-width: 80%; height: auto;"><!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/65.png" alt="" style="max-width: 80%; height: auto;">

每个block的处理方式就是x ^ rol64(x, 7) ^ rol64(x, 19)，也就是json里写出的那个

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/66.png" alt="" style="max-width: 80%; height: auto;">

先还原block

既然每一个block都是x ^ rol64(x, 7) ^ rol64(x, 19)，那也就是说block每一位对应$ x_i \oplus x_{i - 7} \oplus x_{i - 19} $

每一个block都是64个未知数64个方程，能解

```python
F = GF(2)
A = matrix(F, 64, 64)

for i in range(64):
    A[i, i] += 1
    A[i, (i - 7) % 64] += 1
    A[i, (i - 19) % 64] += 1

invA = A.inverse()

raw = []
for block in mixed_blocks:
    y = int(block, 16)
    y_bits = vector(F, [(y >> j) & 1 for j in range(64)])
    x_bits = invA * y_bits
    raw.extend(int(bit) for bit in x_bits)
```

验证一下

```python
print([hex(linear_postprocess(r)) for r in bits_to_words(raw)])
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/67.png" alt="" style="max-width: 80%; height: auto;">

确实没问题啊（）

然后找状态，就硬猜

A、B、C的范围分别是$ 2^{15} $、$ 2^{17} $、$ 2^{19} $

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/68.png" alt="" style="max-width: 80%; height: auto;">

每一位生成的规则是，判断a是否是1，如果是1就给b，否则给c

也就是，(a == 1) ? b : c

因此，按照概率，理论上来说是b的可能跟是c的可能都是50%

但由于有50%的可能b跟c相等

因此如果匹配上的话，b跟raw的相似度应该差不多75%，c也是

```python
bs = []
cs = []
for list, lfsr in zip((bs, cs), (LFSR_B, LFSR_C)):
    for state in range(1, 1 << lfsr[0]):
        reg = LFSR(state, lfsr[0], lfsr[1])

        score = 0
        for r in raw:
            if reg.next_bit() == r:
                score += 1

        list.append((score / 4096, state))

    print("one over")

bs = sorted(bs, reverse = True)
cs = sorted(cs, reverse = True)
print(f"btop: {bs[:5]}")
print(f"ctop: {cs[:5]}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/69.png" alt="" style="max-width: 80%; height: auto;">

很显著啊，第一个大约是75%

然后开始找a

```python
b = 53499
c = 343759

rb = LFSR(b, LFSR_B[0], LFSR_B[1])
rc = LFSR(c, LFSR_C[0], LFSR_C[1])

bits_b = [rb.next_bit() for _ in raw]
bits_c = [rc.next_bit() for _ in raw]

for state in range(1, 1 << LFSR_A[0]):
    ra = LFSR(state, *LFSR_A)

    for z, bi, ci in zip(raw, bits_b, bits_c):
        ai = ra.next_bit()
        pre = bi if ai == 1 else ci
        if pre != z:
            break

    else:
        print(f"a = {state}")
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/70.png" alt="" style="max-width: 80%; height: auto;">

那么扔回生成key，然后调用crypt就行了

```python
import struct
import hashlib

nonce = int("306ee3057d47d2911b22c6b74eb324db", 16)
ciphertext = int("047855b95227b70d08a1581131cd031ef609d3592de723ba7ba58f93d1ad561d858702d04099", 16)

nonce = nonce.to_bytes((nonce.bit_length() + 7) // 8, "big")
ciphertext = ciphertext.to_bytes((ciphertext.bit_length() + 7) // 8, "big")

a = 25357
b = 53499
c = 343759

def derive_key(states):
    material = struct.pack(">HII", states[0], states[1], states[2])
    return hashlib.sha256(b"PCTF-LFSR-2026\x00" + material).digest()

def crypt(data, key, nonce):
    output = bytearray()
    for counter, offset in enumerate(range(0, len(data), 32)):
        stream = hashlib.sha256(key + nonce + struct.pack(">I", counter)).digest()
        block = data[offset:offset + 32]
        output.extend(left ^ right for left, right in zip(block, stream))
    return bytes(output)

print(crypt(ciphertext, derive_key((a, b, c)), nonce))
```

<!-- 这是一张图片，ocr 内容为： -->
<img src="/Picture/WpCTF/Comp/P26W3/Cr/71.png" alt="" style="max-width: 80%; height: auto;">

