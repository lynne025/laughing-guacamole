---
title: "利用micro bit制作指南针（无硬件也可以）"
date: 2025-05-22
tags: [微信公众号, 编程, 机器人, STEM]
---

利用micro bit制作指南针（无硬件也可以）
========================

原创 月半宵夜趣 月半宵夜趣 2025-05-22 10:21 海南

> 原文地址: [https://mp.weixin.qq.com/s/mFn7K5KN5L7A80TP0iS2ow](https://mp.weixin.qq.com/s/mFn7K5KN5L7A80TP0iS2ow)

https://makecode.microbit.org/#  无需魔法

有手就能学会。

很多人会觉得好奇，这个为什么可以做指南针，这是因为micro bit主板里面有磁力感应器，可以感应磁场方向。在这个小小的主板里，有6种感应器，相当于一个全能型的微型电脑，这也是我们编程的神经中枢。

打开官网，可以看到一堆项目，往下拉，找到指南针compass打击打开

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGSsiatRC7loffNOmjF5pdia0ibv5FOZLg0Y0hDbcLcGoO86Hrwp01EaMKQ/640?wx_fmt=png&from=appmsg)

单击以后是这样的：

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGDuVgribwxdRUhd5IhDHKqJVQMia7SH7kRa7O4d7nT46Qs1OnFGrNKj4A/640?wx_fmt=png&from=appmsg)

点击那个方块就进入编程界面

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGzPDEF635icdU1QKTmgiaS4icbFQsFQ9bFxPAUNgmSg29U3cwib6HfibToNQ/640?wx_fmt=png&from=appmsg)

点确定，点就是了，大胆的点

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGlFgRJicZKoghQUiaqNh6CyAmDbznRf1oByJIzM8nQaJrJXvVDc68UoFw/640?wx_fmt=png&from=appmsg)

左上角这个黑色的方块就是主板，它是用3D模拟的方式展示我们的编程结果，即使我们没有一个现实中的主板，我们依然可以复现这个硬件实验。这里有步骤说明，如果看不懂可以点那个紫色的灯泡，里面有答案

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGzDicHNEXzeGwaBYLjk1c3MlnqgFzY5ECD1o03dlJvDAHibpkHmEKxYkQ/640?wx_fmt=png&from=appmsg)

点击大红色的变量工具栏，新建一个变量命名为degrees，中文意思是度数，角度的度数

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGlia3TSEZ3LUKFYicIicgsdAtictTP45FdPAvmaoEAIYksEzM1Xt4ugcic1w/640?wx_fmt=png&from=appmsg)

新建好以后回车，这个大红色这里就出来一堆大红色的积木方块了，这个就是我们刚才自己新建的变量积木，为什么它是变量，因为它一会真的会变，它不是一个固定的数字，固定的数字我们叫做常量，和变量正好相反，变量是会变来变去的。注意此时主板上有一个蓝色的猪鼻子一样的标志，记住它现在的形状！！

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoG39XZSTeSDtS4ERW50ePg1IFl9kDD7Z29pDiamOdibzet1AribkP4JFhpw/640?wx_fmt=png&from=appmsg)

选择紫色的工具栏，找到这个紫色的椭圆积木，拖到右边空白处（工作区）

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGWQeLZ0ict5LV85UHtMia7pChdbicCWibslAGDEcTibbEM2WMNebbdrCiayxg/640?wx_fmt=png&from=appmsg)

你会发现它在一个禁用状态，因为匹配他的启动积木还没安装，所以先不用管它

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGiaiaWw6ve3Xo9mNpQ5EicHVhOc3zc79ItE3GbNYiaVtNym4yWicf92Q9Dpg/640?wx_fmt=png&from=appmsg)

来大红色这里，找到第一个积木，拖出来

像这样套好

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGCLvogrxqc7gB80Wib5chyzlzRwW5V8q1GAWexjnQAhkvhKAIGicGAD4A/640?wx_fmt=png&from=appmsg)

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGujmh3fibNFzKAq7hibo8LGB9Yuywh6ptPpla2zuegicjcico4Z8QhKsGoQ/640?wx_fmt=png&from=appmsg)

把上面那个紫色的椭圆积木拉到设为0那个白色的椭圆里，这句话的意思是让我们刚才设置的degrees启动指南针朝向的功能。

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGU1noyU870kfhgIM18fia6y9ElnMLhwLqRSic9xIjHk8J2SlUib8Xtqv2A/640?wx_fmt=png&from=appmsg)

绿色工具栏找到逻辑模块，把第一个拖出来

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGzUzqW6ft5lalAhe8es2SrlWvRBXzIT45b2gfaMKcoOYdvrR0gicqVFw/640?wx_fmt=png&from=appmsg)

这样套进去，就是一个积木套一个积木拼好就完事了。

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGupQBBD8pnpo0KamqzsnsyKTIYH8J5ZFRKv5CjL8icKxeMwiahPCF7pSg/640?wx_fmt=png&from=appmsg)

来绿色积木这里找到这个两边箭头的积木块，拖出来

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGUWpCnNh8FnSoYpewn0hxicgWwv3GJPlz1bkGhgRSjsmV3XPYIQ0pXKQ/640?wx_fmt=png&from=appmsg)

注意到这两个地方形状一样，所以把这个0=0塞进去

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGvQ9DS1CAYic5UsZjmgwHR0Ya92hGzWstWHrPk1ynUoLXc0hKJxiaKoIQ/640?wx_fmt=png&from=appmsg)

塞进去的样子，然后再去红色积木那里找到我们最开始新建的椭圆变量积木，塞到那个如果里面的白色椭圆处：

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGibSM67yYH1ibtERYoepFw0U2Zlchj2zmJu4vz9cHUlmLW9BtSenIpMaA/640?wx_fmt=png&from=appmsg)

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGDMtHEic9QExAy4RNjjrWu3Iib4ibRJdx0fhowM7JqTZ2uYSFyiattHaTMA/640?wx_fmt=png&from=appmsg)

塞好的样子，下面是小学二年级数学，请调整那个等号右边的三角形，让它变成小于号

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGh4nBiaOKQib5uIFMljKOrvKag5Fib2erQzskrFYYyRFVpUcIZ24Rh1htQ/640?wx_fmt=png&from=appmsg)

把0改成45，神奇的事情要发生了

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGbvtZb8vCrWFoV41xOuKOOB1Wwic2a47icDO2PhrPDTb1O9micgopuYYUA/640?wx_fmt=png&from=appmsg)

注意到主板的变化，那个猪鼻子标志从开始的椭圆变成了一个带尖角指针的形状。把鼠标放上去，可以改变它的角度，现在你知道为什么degrees是一个变量了吧，它真的会变！仅仅有指针还不够，我们要让它能正确的指示东西南北四个方向！

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGMrDlBewk4dE8v95kC1adQZg8golkn5tLuZibMCuATRfqDjpcppD3uicQ/640?wx_fmt=png&from=appmsg)

到蓝色积木工具栏找到第一个积木块，拖出来，把里面的hello改成N，也就是北方的英文缩写

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGuQFTgTXuLFz5klWegbEmoVhcMoBoMp1Egh1wwTNFicmOMiaMXic88fcVA/640?wx_fmt=png&from=appmsg)

  

此时我们调整指针，当度数小于45的时候，主板会显示N，正确指示北方

这是第一个方向，我们要依次做好剩下三个方向的代码，注意到整个方向是360度，四个方向可以把方位切割成四个象限区域，一个象限区域的度数是90度，因此，下一个反向应该是45+90=135度，数学中的坐标知识。

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGMOno6QEtG3RibTEHglmg86eLKx7XFoEscw2ibDQFtaZQwdaicIVshA9Ng/640?wx_fmt=png&from=appmsg)

这里有一个白色的加好，点它，形成if else条件逻辑，有人不会就是卡在这一步。它的意思是如果度数小于45度，指示为N方向，如果小于135度则指示为东方，我们照这样改好：

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGib9gEQnIfiapwXNwsHN7cDOWoHfD1CtLaGkuwu8MmwT18QR1nZPOzzKQ/640?wx_fmt=png&from=appmsg)

然而下一步更难，因为要用到嵌套逻辑，套中套来了

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoG08bk5U8AEa18G6wtmkNwq1eepDeZwNuyVCmE1nPaYRSNcAYyOpLtbA/640?wx_fmt=png&from=appmsg)

这一步改好以后，我们的主板应该可以正常显示东方（E）了。

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoG1w2OXQnWzLg7pr4pjXfSN7dxQiaRfuibRmqSY0HYr2KD5FlwHsZBD1Ow/640?wx_fmt=png&from=appmsg)

这是全部套好的代码，步骤和第一个方向的操作是一样的，只是改一下后面的数字，都是90度管一个区域这样。此时我们的指南针已经具备全部的方向指示功能。

https://makecode.microbit.org/S83537-62032-70589-56391

这是做好的完整项目，可以打开直接在上面的虚拟主板上操控指针辨认方向。

如果有现实的主板，只需要用USB线连接，点击下载即可自动完成烧录，实现真实的指南针功能。但是，下载以后，等待黄色指示灯跳动完毕，屏幕提示进行磁场感应调整，缓慢的水平旋转移动主板，等待全部LED灯点亮一次不满就再来一次，可能时间会比较长，以后完成自检，进入正常磁场指示状态就可以了。 

![](https://mmbiz.qpic.cn/mmbiz_png/TZaiaIvaGzrcOpaAZf8r5XHaVPB5qibWoGMXUWDicB2nicY4pK1OwOsM7VXjBnP15N8wY58ia54Qia2s3eP2m3Wtrc1g/640?wx_fmt=png&from=appmsg)
